#!/usr/bin/env python3
"""Opt-in, dry-run-first project guardrail installer for BeginNerd.

Prepares or writes project-scoped guardrails only inside an explicitly named
project directory:
  1. Appends the canonical five-line Project safety baseline to <target>/AGENTS.md.
  2. Optionally writes a project-scoped harness hook or workspace rule for
     Claude Code, Cursor or Google Antigravity.

Safety boundaries:
  - Dry-run by default: writes nothing unless --apply is passed.
  - Project-scoped only: refuses home/global configuration directories.
  - Non-destructive: appends to AGENTS.md and merges into existing JSON configs
    without clobbering unrelated keys.
  - Honest status: installing configuration is NOT runtime enforcement. Status
    remains ENFORCEMENT NOT VERIFIED until tested with a synthetic canary across
    every read/action route (see docs/security/HARNESS-ACTION-GATES.md).
"""
import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
GOVERNANCE_DOC = REPO_ROOT / "docs" / "governance" / "AGENT-GOVERNANCE.md"
HOOK_SCRIPT = REPO_ROOT / "scripts" / "guardrails" / "read_only_hook.py"
BASELINE_HEADER = "## BeginNerd Project Safety Baseline"
FORBIDDEN_GLOBAL_NAMES = frozenset({".claude", ".cursor", ".gemini", ".codex", ".config", ".ssh"})


def load_canonical_baseline(governance_path: Path = GOVERNANCE_DOC) -> list[str]:
    """Extract the exact five-line Project safety baseline from canonical governance."""
    text = governance_path.read_text(encoding="utf-8")
    match = re.search(
        r"### Project safety baseline.*?```\s*\n(.*?)\n```",
        text,
        flags=re.DOTALL,
    )
    if not match:
        raise ValueError(f"Project safety baseline block not found in {governance_path}")
    lines = [line.strip() for line in match.group(1).splitlines() if line.strip()]
    if len(lines) != 5 or not all(line.startswith("- ") for line in lines):
        raise ValueError(f"Expected 5 bullet lines in Project safety baseline, found {len(lines)}")
    return lines


def validate_project_target(raw_target: str | Path) -> Path:
    """Validate an existing project directory and refuse global/home config targets."""
    if not raw_target or not str(raw_target).strip():
        raise ValueError("Target project directory is required.")
    candidate = Path(raw_target)
    if not candidate.exists() or not candidate.is_dir():
        raise ValueError(f"Target directory does not exist or is not a directory: {candidate}")
    resolved = candidate.resolve(strict=True)
    home = Path.home().resolve()
    if resolved == home:
        raise ValueError("Refusing to target user home directory; choose a specific project root.")
    if resolved.parent == home and resolved.name.lower() in FORBIDDEN_GLOBAL_NAMES:
        raise ValueError(f"Refusing to modify global harness/config directory: {resolved}")
    return resolved


def build_baseline_block(lines: list[str]) -> str:
    return (
        f"{BASELINE_HEADER}\n\n"
        + "\n".join(lines)
        + "\n\n"
        + "<!-- Source: BeginNerd Project safety baseline (instruction guidance, ENFORCEMENT NOT VERIFIED). -->\n"
    )


def plan_agents_md_update(target: Path, lines: list[str]) -> tuple[Path, str, bool]:
    """Return (path, next_content, changed) for idempotent append to AGENTS.md."""
    agents_path = target / "AGENTS.md"
    existing = agents_path.read_text(encoding="utf-8") if agents_path.is_file() else ""
    if all(line in existing for line in lines):
        return agents_path, existing, False
    block = build_baseline_block(lines)
    if not existing.strip():
        updated = "# Project Agent Instructions\n\n" + block
    else:
        updated = existing.rstrip("\n") + "\n\n" + block
    return agents_path, updated, True


def _merge_json_file(path: Path) -> dict:
    if not path.is_file():
        return {}
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return {}
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError(f"Existing JSON file must contain an object: {path}")
    return data


def _hook_command(harness: str, target: Path, hook_script: Path = HOOK_SCRIPT) -> str:
    script_posix = hook_script.resolve().as_posix()
    root_posix = target.resolve().as_posix()
    return f'python3 "{script_posix}" --harness {harness} --root "{root_posix}"'


def plan_harness_artifact(
    target: Path,
    harness: str,
    lines: list[str],
    *,
    hook_script: Path = HOOK_SCRIPT,
) -> tuple[Path, str, bool, str]:
    """Return (path, content, changed, note) for a project-scoped harness config."""
    if harness == "claude":
        cfg_path = target / ".claude" / "settings.local.json"
        data = _merge_json_file(cfg_path)
        hooks = data.setdefault("hooks", {})
        if not isinstance(hooks, dict):
            raise ValueError(f"Expected object at 'hooks' in {cfg_path}")
        pre = hooks.setdefault("PreToolUse", [])
        if not isinstance(pre, list):
            raise ValueError(f"Expected list at 'hooks.PreToolUse' in {cfg_path}")
        cmd = _hook_command("claude", target, hook_script)
        entry = {
            "matcher": "Read|Grep|Glob|LS",
            "hooks": [{"type": "command", "command": cmd}],
        }
        already = any(
            isinstance(item, dict)
            and any(
                isinstance(h, dict) and h.get("command") == cmd
                for h in (item.get("hooks") or [])
            )
            for item in pre
        )
        if not already:
            pre.append(entry)
        content = json.dumps(data, indent=2) + "\n"
        note = "Project-scoped Claude Code PreToolUse hook (strict read-only profile)."
        return cfg_path, content, not already, note

    if harness == "cursor":
        cfg_path = target / ".cursor" / "hooks.json"
        data = _merge_json_file(cfg_path)
        data.setdefault("version", 1)
        hooks = data.setdefault("hooks", {})
        if not isinstance(hooks, dict):
            raise ValueError(f"Expected object at 'hooks' in {cfg_path}")
        pre = hooks.setdefault("preToolUse", [])
        if not isinstance(pre, list):
            raise ValueError(f"Expected list at 'hooks.preToolUse' in {cfg_path}")
        cmd = _hook_command("cursor", target, hook_script)
        entry = {"command": cmd, "failClosed": True}
        already = any(isinstance(item, dict) and item.get("command") == cmd for item in pre)
        if not already:
            pre.append(entry)
        content = json.dumps(data, indent=2) + "\n"
        note = "Project-scoped Cursor preToolUse hook (failClosed strict read-only profile)."
        return cfg_path, content, not already, note

    if harness == "antigravity":
        rule_path = target / ".agents" / "rules" / "beginnerd-safety-baseline.md"
        desired = (
            "---\n"
            "trigger: always_on\n"
            "---\n\n"
            + build_baseline_block(lines)
        )
        existing = rule_path.read_text(encoding="utf-8") if rule_path.is_file() else ""
        note = "Project-scoped Antigravity workspace rule (guidance layer, not a tool hook)."
        return rule_path, desired, existing != desired, note

    raise ValueError(f"Unsupported harness: {harness}")


def run_installer(
    target_dir: str | Path,
    *,
    include_baseline: bool = True,
    harness: str | None = None,
    apply: bool = False,
    governance_path: Path = GOVERNANCE_DOC,
    hook_script: Path = HOOK_SCRIPT,
) -> dict:
    """Plan or apply project-scoped BeginNerd guardrails and return structured report."""
    target = validate_project_target(target_dir)
    lines = load_canonical_baseline(governance_path)
    actions = []

    if include_baseline:
        path, content, changed = plan_agents_md_update(target, lines)
        actions.append({
            "kind": "baseline",
            "path": str(path),
            "changed": changed,
            "note": "Append canonical 5-line Project safety baseline to AGENTS.md.",
            "content": content,
        })

    if harness:
        path, content, changed, note = plan_harness_artifact(
            target, harness, lines, hook_script=hook_script
        )
        actions.append({
            "kind": f"harness:{harness}",
            "path": str(path),
            "changed": changed,
            "note": note,
            "content": content,
        })

    written = []
    if apply:
        for item in actions:
            if item["changed"]:
                out = Path(item["path"])
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(item["content"], encoding="utf-8", newline="\n")
                written.append(item["path"])

    return {
        "mode": "apply" if apply else "dry-run",
        "target": str(target),
        "enforcement_status": "ENFORCEMENT NOT VERIFIED",
        "enforcement_note": (
            "Installing baseline text or hook configuration does not prove runtime "
            "enforcement. Test with a synthetic canary across every read/action route "
            "per docs/security/HARNESS-ACTION-GATES.md."
        ),
        "actions": [
            {k: v for k, v in item.items() if k != "content"} for item in actions
        ],
        "written": written,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target",
        required=True,
        help="Existing project root directory (global/home config directories are refused).",
    )
    parser.add_argument(
        "--harness",
        choices=("claude", "cursor", "antigravity"),
        default=None,
        help="Optional project-scoped harness config to prepare or write.",
    )
    parser.add_argument(
        "--no-baseline",
        action="store_true",
        help="Skip appending the 5-line Project safety baseline to AGENTS.md.",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write the planned project-scoped files (default is dry-run with zero writes).",
    )
    args = parser.parse_args(argv)

    if args.no_baseline and not args.harness:
        parser.error("Nothing selected: omit --no-baseline or specify --harness.")

    try:
        report = run_installer(
            args.target,
            include_baseline=not args.no_baseline,
            harness=args.harness,
            apply=args.apply,
        )
    except ValueError as exc:
        sys.stderr.write(f"ERROR: {exc}\n")
        return 2

    sys.stdout.write(json.dumps(report, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
