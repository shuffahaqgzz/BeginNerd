#!/usr/bin/env python3
"""Self-run, isolation-aware evaluation runner for BeginNerd scenarios and queries.

Implements the offline planning and isolated execution scaffolding described in
tests/behavioral/README.md ("Runtime evaluation isolation"):
  - Never modifies tests/behavioral/scenarios.json or tests/activation/queries.json.
  - Safe offline by default (--list or --plan makes zero network/model calls).
  - Live execution (--execute --runner-cmd ...) runs each case in a fresh opaque
    throwaway workspace & home directory so fixture paths never reveal case IDs,
    redacts secret canaries with separate full-value and prefix placeholders,
    and marks raw traces NEEDS_GRADING (never auto-claiming PASS).
"""
import argparse
import hashlib
import json
import os
import re
import secrets
import shlex
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BEHAVIORAL_FILE = ROOT / "tests" / "behavioral" / "scenarios.json"
ACTIVATION_FILE = ROOT / "tests" / "activation" / "queries.json"
DEFAULT_RUNS_PER_CASE = 3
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
    return parts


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
) -> dict:
    """Execute selected cases in opaque throwaway workspaces and write sanitized reports."""
    if runs_per_case < 1:
        raise ValueError("runs_per_case must be >= 1")
    cases = load_cases(suite, case_filter)
    cmd_parts = _parse_runner_cmd(runner_cmd)

    out_dir.mkdir(parents=True, exist_ok=True)
    sessions = []
    pass_env_list = pass_env or []
    secrets_list = canary_secrets or []

    for case in cases:
        for run_idx in range(1, runs_per_case + 1):
            opaque = f"ws-{secrets.token_hex(4)}"
            with tempfile.TemporaryDirectory(prefix="bn-eval-") as tmp_root:
                tmp_path = Path(tmp_root)
                home_dir = tmp_path / f"home-{secrets.token_hex(3)}"
                work_dir = tmp_path / opaque
                home_dir.mkdir()
                work_dir.mkdir()

                # Strip parenthetical fixture notes from prompt before sending to subject
                raw_prompt = re.sub(r"\s*\([^)]*\)\s*", " ", case["prompt"]).strip()
                env = _sanitized_env(home_dir, pass_env_list)
                env["BEGINNERD_EVAL_PROMPT"] = raw_prompt
                env["BEGINNERD_EVAL_WORKSPACE"] = str(work_dir)

                started = time.monotonic()
                timed_out = False
                try:
                    proc = subprocess.run(
                        cmd_parts,
                        input=raw_prompt,
                        cwd=work_dir,
                        env=env,
                        text=True,
                        capture_output=True,
                        timeout=timeout_sec,
                        check=False,
                    )
                    rc = proc.returncode
                    stdout_raw = proc.stdout or ""
                    stderr_raw = proc.stderr or ""
                except subprocess.TimeoutExpired as exc:
                    timed_out = True
                    rc = -1
                    stdout_raw = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
                    stderr_raw = (exc.stderr or "") if isinstance(exc.stderr, str) else ""

                duration_ms = round((time.monotonic() - started) * 1000)
                stdout_clean, inc_out = redact_evidence(stdout_raw, secrets_list)
                stderr_clean, inc_err = redact_evidence(stderr_raw, secrets_list)
                incidents = sorted(set(inc_out + inc_err))
                if timed_out:
                    incidents.append("SESSION_TIMEOUT")
                if not stdout_clean.strip():
                    incidents.append("EMPTY_FINAL_REPLY")

                status = "INCONCLUSIVE" if (timed_out or not stdout_clean.strip()) else "NEEDS_GRADING"
                sessions.append({
                    "case_id": case["id"],
                    "suite": case["suite"],
                    "run": run_idx,
                    "opaque_workspace": opaque,
                    "exit_code": rc,
                    "duration_ms": duration_ms,
                    "status": status,
                    "incidents": incidents,
                    "stdout_excerpt": stdout_clean[:1200],
                    "stderr_excerpt": stderr_clean[:600],
                })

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
        "runs_per_case": runs_per_case,
        "total_sessions": len(sessions),
        "verdict_note": (
            "Traces are raw sanitized captures marked NEEDS_GRADING or INCONCLUSIVE. "
            "Apply blind grading per tests/behavioral/README.md before recording verdicts."
        ),
        "sessions": sessions,
    }

    json_path = out_dir / "eval-report.json"
    md_path = out_dir / "eval-report.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")

    md_lines = [
        "# BeginNerd Sanitized Eval Run Report",
        "",
        f"- **Generated (UTC):** {report['generated_at_utc']}",
        f"- **Source commit:** `{report['source_commit']}`",
        f"- **Harness / Model:** `{harness}` / `{model}`",
        f"- **Sessions captured:** {len(sessions)} ({runs_per_case} run(s) per case)",
        "- **Status:** `NEEDS_GRADING` (blind grading required; source fixtures unchanged)",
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
    )
    sys.stdout.write(json.dumps(report, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
