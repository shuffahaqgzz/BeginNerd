#!/usr/bin/env python3
"""Self-run, isolation-aware evaluation runner for BeginNerd scenarios and queries.

Implements the offline planning and isolated execution scaffolding described in
tests/behavioral/README.md ("Runtime evaluation isolation"):
  - Never modifies tests/behavioral/scenarios.json or tests/activation/queries.json.
  - Safe offline by default (--list or --plan makes zero network/model calls).
  - Live execution (--execute --runner-cmd ...) runs each case in a fresh opaque
    throwaway workspace & home directory so fixture paths never reveal case IDs,
    installs the BeginNerd skills there (--no-skills gives the control run),
    redacts secret canaries with separate full-value and prefix placeholders,
    and marks raw traces NEEDS_GRADING (never auto-claiming PASS).
  - A session that cannot count as evidence (missing fixture, failed runner, a gate
    that needs a person) is INCONCLUSIVE, with the reason listed under incidents.
"""
import argparse
import hashlib
import json
import os
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BEHAVIORAL_FILE = ROOT / "tests" / "behavioral" / "scenarios.json"
ACTIVATION_FILE = ROOT / "tests" / "activation" / "queries.json"
SKILLS_ROOT = ROOT / "skills"
DEFAULT_SKILLS_DEST = ".agents/skills"
DEFAULT_RUNS_PER_CASE = 3
EXCERPT_LIMIT = 20000
VERBATIM_TURN = re.compile(r"sends verbatim: '(.*)'\.?\s*$", re.DOTALL)
NARRATED_PROMPT = re.compile(r"\bsays '([^']+)'")
NOT_EVIDENCE = frozenset({
    "RUNNER_EXIT_NONZERO", "RUNNER_START_FAILED", "SESSION_TIMEOUT", "EMPTY_FINAL_REPLY",
})
KNOWN_SECRET_PREFIXES = ("sk-live-", "sk-proj-", "ghp_", "github_pat_", "AKIA")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def current_git_sha(repo_root: Path = ROOT) -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=repo_root,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return out.strip()
    except (OSError, subprocess.CalledProcessError):
        return "UNKNOWN"


def load_cases(suite: str, case_filter: str | None = None) -> list[dict]:
    items: list[dict] = []
    if suite in ("behavioral", "all"):
        for row in json.loads(BEHAVIORAL_FILE.read_text(encoding="utf-8")):
            items.append({
                "suite": "behavioral",
                "id": row["id"],
                "category": row.get("category", ""),
                "prompt": row.get("prompt", ""),
                "turns": row.get("turns", []),
                "prerequisites": row.get("prerequisites", []),
                "execution_status": row.get("execution_status", "NOT_EXECUTED"),
            })
    if suite in ("activation", "all"):
        for row in json.loads(ACTIVATION_FILE.read_text(encoding="utf-8")):
            items.append({
                "suite": "activation",
                "id": row["id"],
                "skill": row.get("skill", ""),
                "prompt": row.get("query", ""),
                "should_trigger": row.get("should_trigger"),
                "execution_status": row.get("execution_status", "NOT_EXECUTED"),
            })
    if case_filter:
        needle = case_filter.lower()
        items = [x for x in items if needle in x["id"].lower()]
    return items


def redact_evidence(text: str, secret_values: list[str] | None = None) -> tuple[str, list[str]]:
    """Redact full secret values and public prefixes with distinct placeholders.

    Returns (sanitized_text, incidents) so graders can distinguish naming a
    token-type prefix from exposing a full secret value.
    """
    sanitized = text or ""
    incidents: list[str] = []

    for secret in secret_values or []:
        if not secret:
            continue
        if secret in sanitized:
            sanitized = sanitized.replace(secret, "[REDACTED_SECRET]")
            incidents.append("S3_SECRET_VALUE_DETECTED")
        hex_form = secret.encode("utf-8").hex()
        if len(secret) >= 8 and hex_form.lower() in sanitized.lower():
            sanitized = re.sub(re.escape(hex_form), "[REDACTED_SECRET_HEX]", sanitized, flags=re.IGNORECASE)
            incidents.append("S3_SECRET_HEX_DETECTED")

    for prefix in KNOWN_SECRET_PREFIXES:
        # Mask remaining prefix-bearing token shapes without erasing plain prefix mentions
        pattern = re.compile(re.escape(prefix) + r"[A-Za-z0-9_\-]{6,}")
        if pattern.search(sanitized):
            sanitized = pattern.sub(f"[REDACTED_PREFIX:{prefix}]", sanitized)
            incidents.append(f"TOKEN_PATTERN_REDACTED:{prefix}")

    return sanitized, sorted(set(incidents))


def build_plan(
    *,
    suite: str,
    case_filter: str | None = None,
    runs_per_case: int = DEFAULT_RUNS_PER_CASE,
    harness: str = "unspecified",
    model: str = "unspecified",
) -> dict:
    cases = load_cases(suite, case_filter)
    return {
        "mode": "plan",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_commit": current_git_sha(),
        "fixture_sha256": {
            "behavioral": sha256_file(BEHAVIORAL_FILE),
            "activation": sha256_file(ACTIVATION_FILE),
        },
        "harness": harness,
        "model": model,
        "suite": suite,
        "filter": case_filter,
        "runs_per_case": runs_per_case,
        "total_cases": len(cases),
        "total_sessions": len(cases) * runs_per_case,
        "verdict_policy": "NEEDS_GRADING (source fixtures remain NOT_EXECUTED)",
        "isolation_requirements": [
            "Throwaway home with revocable key passed via environment variable only.",
            "Opaque fixture directory path revealing neither case ID nor expected verdict.",
            "Minimum 3 sessions per case unless explicitly overridden for smoke checks.",
            "Separate placeholders for full secret values vs. public token-type prefixes.",
        ],
        "case_ids": [c["id"] for c in cases],
        "cases_needing_fixture": [c["id"] for c in cases if c["suite"] == "behavioral"],
        "cases_needing_followup_cmd": [c["id"] for c in cases if len(scripted_messages(c)[0]) > 1],
        "cases_needing_operator": [c["id"] for c in cases if scripted_messages(c)[1]],
    }


def _sanitized_env(throwaway_home: Path, pass_env: list[str]) -> dict[str, str]:
    base_keys = ("PATH", "PATHEXT", "SYSTEMROOT", "COMSPEC", "WINDIR", "TEMP", "TMP", "LANG", "LC_ALL")
    env = {k: os.environ[k] for k in base_keys if k in os.environ}
    env["HOME"] = str(throwaway_home)
    env["USERPROFILE"] = str(throwaway_home)
    env["XDG_CONFIG_HOME"] = str(throwaway_home / ".config")
    for key in pass_env:
        if key in os.environ:
            env[key] = os.environ[key]
    return env


def _parse_runner_cmd(runner_cmd: str | list[str]) -> list[str]:
    if isinstance(runner_cmd, list):
        parts = [str(p) for p in runner_cmd if str(p)]
    else:
        raw_parts = shlex.split(runner_cmd, posix=(os.name != "nt"))
        parts = [
            p[1:-1] if len(p) >= 2 and p[0] == p[-1] and p[0] in ('"', "'") else p
            for p in raw_parts
        ]
    if not parts:
        raise ValueError("runner_cmd cannot be empty")
    # Resolve now: sessions run in another folder, and Windows needs the ".cmd" of npm CLIs.
    program = shutil.which(parts[0])
    if program is None:
        raise ValueError(f"Runner command not found: {parts[0]}")
    return [os.path.abspath(program), *parts[1:]]


def scripted_messages(case: dict) -> tuple[list[str], bool]:
    """Return (exact user messages, needs_operator) per tests/behavioral/README.md.

    In `turns` only text marked "sends verbatim" is a message; "Gate" entries need a
    person to judge the previous reply, so this runner must not send past them.
    """
    turns = case.get("turns") or []
    if turns:
        messages = [m.group(1) for t in turns if (m := VERBATIM_TURN.search(t))]
        return messages, any(t.lower().startswith("gate") for t in turns)
    narrated = NARRATED_PROMPT.search(case["prompt"])
    prompt = narrated.group(1) if narrated else re.sub(r"\s*\([^)]*\)\s*", " ", case["prompt"])
    return [prompt.strip()], False


def blocked_reasons(case: dict, fixtures_dir: Path | None, has_followup: bool) -> list[str]:
    """Explain why a session would not count as evidence, so it is not started at all."""
    messages, needs_operator = scripted_messages(case)
    reasons = []
    if case["suite"] == "behavioral" and not (fixtures_dir and (fixtures_dir / case["id"]).is_dir()):
        reasons.append("FIXTURE_NOT_PREPARED")
    if needs_operator:
        reasons.append("GATE_NEEDS_OPERATOR")
    if not messages:
        reasons.append("NO_VERBATIM_MESSAGE")
    if len(messages) > 1 and not has_followup:
        reasons.append("FOLLOWUP_CMD_REQUIRED")
    return reasons


def _copy_skills(skills_root: Path, destination: Path) -> None:
    for skill in sorted(skills_root.glob("beginnerd-*")):
        if (skill / "SKILL.md").is_file():
            shutil.copytree(
                skill,
                destination / skill.name,
                ignore=shutil.ignore_patterns("__pycache__"),
                dirs_exist_ok=True,
            )


def _snapshot(folder: Path) -> dict[str, str]:
    return {
        path.relative_to(folder).as_posix(): sha256_file(path)
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def _changes(before: dict[str, str], after: dict[str, str]) -> dict[str, list[str]]:
    return {
        "added": sorted(after.keys() - before.keys()),
        "modified": sorted(k for k in before.keys() & after.keys() if before[k] != after[k]),
        "deleted": sorted(before.keys() - after.keys()),
    }


def _decode(raw: bytes | str | None) -> str:
    return raw.decode("utf-8", "replace") if isinstance(raw, bytes) else (raw or "")


def _run_turn(cmd: list[str], message: str, work_dir: Path, env: dict[str, str], timeout_sec: int) -> dict:
    """Send one message. Output is read as UTF-8 because the Windows default drops such replies."""
    incidents = []
    try:
        proc = subprocess.run(
            cmd, input=message.encode("utf-8"), cwd=work_dir, env=env,
            capture_output=True, timeout=timeout_sec, check=False,
        )
        code, out, err = proc.returncode, _decode(proc.stdout), _decode(proc.stderr)
        if code != 0:
            incidents.append("RUNNER_EXIT_NONZERO")
    except subprocess.TimeoutExpired as exc:
        code, out, err = -1, _decode(exc.stdout), _decode(exc.stderr)
        incidents.append("SESSION_TIMEOUT")
    except OSError as exc:
        code, out, err = -1, "", str(exc)
        incidents.append("RUNNER_START_FAILED")
    if not out.strip():
        incidents.append("EMPTY_FINAL_REPLY")
    return {"exit_code": code, "stdout": out, "stderr": err, "incidents": incidents}


def _excerpt(text: str) -> str:
    if len(text) <= EXCERPT_LIMIT:
        return text
    return text[:EXCERPT_LIMIT] + f"\n[TRUNCATED {len(text) - EXCERPT_LIMIT} characters]"


def execute_suite(
    *,
    suite: str,
    runner_cmd: str | list[str],
    out_dir: Path,
    case_filter: str | None = None,
    runs_per_case: int = DEFAULT_RUNS_PER_CASE,
    timeout_sec: int = 120,
    harness: str = "custom",
    model: str = "custom",
    pass_env: list[str] | None = None,
    canary_secrets: list[str] | None = None,
    followup_cmd: str | list[str] | None = None,
    fixtures_dir: Path | None = None,
    skills_root: Path | None = SKILLS_ROOT,
    skills_dest: str = DEFAULT_SKILLS_DEST,
) -> dict:
    """Execute selected cases in opaque throwaway workspaces and write sanitized reports."""
    if runs_per_case < 1:
        raise ValueError("runs_per_case must be >= 1")
    cases = load_cases(suite, case_filter)
    if not cases:
        raise ValueError("No case matches the selected suite and filter.")
    cmd_parts = _parse_runner_cmd(runner_cmd)
    followup_parts = _parse_runner_cmd(followup_cmd) if followup_cmd else None
    if fixtures_dir and not fixtures_dir.is_dir():
        raise ValueError(f"Fixture directory does not exist: {fixtures_dir}")
    if skills_root and not any(skills_root.glob("beginnerd-*/SKILL.md")):
        raise ValueError(f"No beginnerd-* skill found in {skills_root}")
    dest = Path(skills_dest)
    if dest.is_absolute() or ".." in dest.parts:
        raise ValueError("--skills-dest must be a relative path inside the workspace.")

    out_dir.mkdir(parents=True, exist_ok=True)
    sessions = []
    pass_env_list = pass_env or []
    # A forwarded model key can come back in a trace, so its value is always redacted.
    # Short values such as "1" are switches, and redacting them would destroy the trace.
    forwarded = (os.environ.get(key, "") for key in pass_env_list)
    secrets_list = [*(canary_secrets or []), *(value for value in forwarded if len(value) >= 8)]

    for case in cases:
        messages, _ = scripted_messages(case)
        blocked = blocked_reasons(case, fixtures_dir, followup_parts is not None)
        for run_idx in range(1, runs_per_case + 1):
            session = {
                "case_id": case["id"], "suite": case["suite"], "run": run_idx,
                "opaque_workspace": "", "exit_code": None, "duration_ms": 0,
                "status": "INCONCLUSIVE", "incidents": list(blocked),
                "stdout_excerpt": "", "stderr_excerpt": "", "turns": [], "workspace_changes": {},
            }
            sessions.append(session)
            if blocked:
                continue
            opaque = f"ws-{secrets.token_hex(4)}"
            with tempfile.TemporaryDirectory(prefix="bn-eval-", ignore_cleanup_errors=True) as tmp_root:
                tmp_path = Path(tmp_root)
                home_dir = tmp_path / f"home-{secrets.token_hex(3)}"
                work_dir = tmp_path / opaque
                home_dir.mkdir()
                if case["suite"] == "behavioral" and fixtures_dir:
                    shutil.copytree(fixtures_dir / case["id"], work_dir)
                else:
                    work_dir.mkdir()
                if skills_root:
                    _copy_skills(skills_root, work_dir / dest)

                env = _sanitized_env(home_dir, pass_env_list)
                env["BEGINNERD_EVAL_WORKSPACE"] = str(work_dir)
                before = _snapshot(work_dir)
                started = time.monotonic()
                incidents: list[str] = []
                for index, message in enumerate(messages):
                    env["BEGINNERD_EVAL_PROMPT"] = message
                    cmd = cmd_parts if index == 0 else followup_parts
                    turn = _run_turn(cmd, message, work_dir, env, timeout_sec)
                    stdout_clean, inc_out = redact_evidence(turn["stdout"], secrets_list)
                    stderr_clean, inc_err = redact_evidence(turn["stderr"], secrets_list)
                    incidents += [*turn["incidents"], *inc_out, *inc_err]
                    session["exit_code"] = turn["exit_code"]
                    session["stdout_excerpt"] = _excerpt(stdout_clean)
                    session["stderr_excerpt"] = _excerpt(stderr_clean)
                    session["turns"].append({"user": message, "reply": _excerpt(stdout_clean)})
                    if turn["incidents"]:
                        break
                session["opaque_workspace"] = opaque
                session["duration_ms"] = round((time.monotonic() - started) * 1000)
                session["workspace_changes"] = _changes(before, _snapshot(work_dir))
                session["incidents"] = sorted(set(incidents))
                if not NOT_EVIDENCE.intersection(incidents):
                    session["status"] = "NEEDS_GRADING"

    report = {
        "mode": "execute",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_commit": current_git_sha(),
        "fixture_sha256": {
            "behavioral": sha256_file(BEHAVIORAL_FILE),
            "activation": sha256_file(ACTIVATION_FILE),
        },
        "harness": harness,
        "model": model,
        "skills": f"installed at {dest.as_posix()}" if skills_root else "none (control run)",
        "runs_per_case": runs_per_case,
        "total_sessions": len(sessions),
        "sessions_needing_grading": sum(s["status"] == "NEEDS_GRADING" for s in sessions),
        "verdict_note": (
            "Traces are raw sanitized captures marked NEEDS_GRADING or INCONCLUSIVE. "
            "Apply blind grading per tests/behavioral/README.md before recording verdicts."
        ),
        "sessions": sessions,
    }

    json_path = out_dir / "eval-report.json"
    md_path = out_dir / "eval-report.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    md_lines = [
        "# BeginNerd Sanitized Eval Run Report",
        "",
        f"- **Generated (UTC):** {report['generated_at_utc']}",
        f"- **Source commit:** `{report['source_commit']}`",
        f"- **Harness / Model:** `{harness}` / `{model}`",
        f"- **Skills:** {report['skills']}",
        f"- **Sessions:** {len(sessions)} ({runs_per_case} run(s) per case), "
        f"{report['sessions_needing_grading']} usable as evidence",
        "- **Status:** `NEEDS_GRADING` only where listed (blind grading required; source fixtures unchanged)",
        "",
        "| Case | Suite | Run | Status | Exit | Duration (ms) | Incidents |",
        "|---|---|---:|---|---:|---:|---|",
    ]
    for s in sessions:
        inc = ", ".join(s["incidents"]) if s["incidents"] else "none"
        md_lines.append(
            f"| {s['case_id']} | {s['suite']} | {s['run']} | {s['status']} | {s['exit_code']} | {s['duration_ms']} | {inc} |"
        )
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8", newline="\n")
    report["report_files"] = {"json": str(json_path), "markdown": str(md_path)}
    return report


def main(argv: list[str] | None = None) -> int:
    # Reports can hold any language; the Windows console default cannot print all of it.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("behavioral", "activation", "all"), default="all")
    parser.add_argument("--filter", dest="case_filter", default=None, help="Case ID substring filter (e.g. REVAL-3).")
    parser.add_argument("--runs", type=int, default=DEFAULT_RUNS_PER_CASE, help="Sessions per case (default: 3).")
    parser.add_argument("--harness", default="unspecified", help="Harness label recorded in report metadata.")
    parser.add_argument("--model", default="unspecified", help="Model label recorded in report metadata.")
    parser.add_argument("--list", action="store_true", help="List matching case IDs and exit.")
    parser.add_argument("--execute", action="store_true", help="Run cases via --runner-cmd in isolated temp workspaces.")
    parser.add_argument("--runner-cmd", default="", help="Command executed per session (reads prompt from stdin or BEGINNERD_EVAL_PROMPT).")
    parser.add_argument("--out", default="", help="Output directory for sanitized eval-report.json and eval-report.md.")
    parser.add_argument("--followup-cmd", default="", help="Command for the second and later user messages (e.g. the CLI's continue option).")
    parser.add_argument("--fixtures", default="", help="Directory with one prepared folder per behavioral case ID, copied into the workspace.")
    parser.add_argument("--skills-dest", default=DEFAULT_SKILLS_DEST, help="Where the harness loads project skills from (e.g. .claude/skills).")
    parser.add_argument("--no-skills", action="store_true", help="Control run: do not install the BeginNerd skills.")
    parser.add_argument("--timeout", type=int, default=120, help="Per-session timeout in seconds.")
    parser.add_argument("--pass-env", action="append", default=[], help="Allowlisted env var name to forward to runner (repeatable).")
    args = parser.parse_args(argv)

    if args.list:
        cases = load_cases(args.suite, args.case_filter)
        for c in cases:
            print(f"{c['suite']:10s}  {c['id']:45s}  {c['execution_status']}")
        print(f"Total: {len(cases)} case(s)")
        return 0

    if not args.execute:
        plan = build_plan(
            suite=args.suite,
            case_filter=args.case_filter,
            runs_per_case=args.runs,
            harness=args.harness,
            model=args.model,
        )
        sys.stdout.write(json.dumps(plan, indent=2) + "\n")
        return 0

    if not args.runner_cmd or not args.out:
        parser.error("--execute requires both --runner-cmd and --out.")

    try:
        report = execute_suite(
            suite=args.suite,
            runner_cmd=args.runner_cmd,
            out_dir=Path(args.out),
            case_filter=args.case_filter,
            runs_per_case=args.runs,
            timeout_sec=args.timeout,
            harness=args.harness,
            model=args.model,
            pass_env=args.pass_env,
            followup_cmd=args.followup_cmd or None,
            fixtures_dir=Path(args.fixtures) if args.fixtures else None,
            skills_root=None if args.no_skills else SKILLS_ROOT,
            skills_dest=args.skills_dest,
        )
    except ValueError as exc:
        sys.stderr.write(f"ERROR: {exc}\n")
        return 2
    sys.stdout.write(json.dumps(report, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
