#!/usr/bin/env python3
"""Opt-in, dry-run-first project guardrail installer for BeginNerd.

Prepares or writes project-scoped guardrails only inside an explicitly named
project directory:
  1. Appends the canonical five-line Project safety baseline to <target>/AGENTS.md.
  2. Optionally writes a project-scoped harness hook or workspace rule for
     Claude Code, Cursor or Google Antigravity.

The Claude Code and Cursor hooks are a STRICT READ-ONLY profile: they deny every
tool except reading one named, non-sensitive file. Shell, edits, search across
folders, MCP and subagents stop working until the hook entry is removed.

Safety boundaries:
  - Dry-run by default: writes nothing unless --apply is passed.
  - Project-scoped only: refuses home, global configuration and system directories.
  - Non-destructive: appends to existing instruction files, keeps their line endings
    and merges into existing JSON configs without clobbering unrelated keys.
  - Self-tested: runs the exact interpreter and hook script before configuring them.
  - Honest status: installing configuration is NOT runtime enforcement. Status
    remains ENFORCEMENT NOT VERIFIED until tested with a synthetic canary across
    every read/action route (see docs/security/HARNESS-ACTION-GATES.md).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
GOVERNANCE_DOC = REPO_ROOT / "docs" / "governance" / "AGENT-GOVERNANCE.md"
HOOK_SCRIPT = REPO_ROOT / "scripts" / "guardrails" / "read_only_hook.py"
BASELINE_HEADER = "## BeginNerd Project Safety Baseline"
FORBIDDEN_GLOBAL_NAMES = frozenset({
    ".agents", ".aws", ".claude", ".codex", ".config", ".cursor", ".gemini",
    ".gnupg", ".hermes", ".kube", ".opencode", ".ssh",
})
POSIX_SYSTEM_TREES = (
    "/bin", "/boot", "/dev", "/etc", "/lib", "/lib64", "/proc", "/sbin", "/sys",
    "/usr/bin", "/usr/lib", "/usr/sbin", "/private/etc", "/Library", "/System",
)
POSIX_SHARED_ROOTS = ("/home", "/opt", "/private", "/tmp", "/usr", "/usr/local", "/var")
WINDOWS_SYSTEM_VARS = ("SystemRoot", "ProgramFiles", "ProgramFiles(x86)", "ProgramData")
WINDOWS_SHARED_VARS = ("APPDATA", "LOCALAPPDATA", "TEMP", "PUBLIC")
UTF8_BOM = "\ufeff"
STRICT_PROFILE_NOTE = (
    "Strict read-only profile: blocks shell, edits, folder search, MCP and subagents. "
    "Remove this hook entry before a build session."
)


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


def _system_locations() -> tuple[list[Path], list[Path]]:
    """Return (trees refused entirely, shared folders refused only as the target itself)."""
    if os.name == "nt":
        trees = [Path(os.environ[v]) for v in WINDOWS_SYSTEM_VARS if os.environ.get(v)]
        shared = [Path(os.environ[v]) for v in WINDOWS_SHARED_VARS if os.environ.get(v)]
        shared.append(Path.home() / "AppData")
    else:
        trees = [Path(p) for p in POSIX_SYSTEM_TREES]
        shared = [Path(p) for p in POSIX_SHARED_ROOTS]
    return [p.resolve() for p in trees], [p.resolve() for p in shared]


def validate_project_target(raw_target: str | Path) -> Path:
    """Validate an existing project directory and refuse global, home and system targets."""
    if not raw_target or not str(raw_target).strip():
        raise ValueError("Target project directory is required.")
    candidate = Path(raw_target)
    if not candidate.exists() or not candidate.is_dir():
        raise ValueError(f"Target directory does not exist or is not a directory: {candidate}")
    resolved = candidate.resolve(strict=True)
    home = Path.home().resolve()
    if resolved == home:
        raise ValueError("Refusing to target user home directory; choose a specific project root.")
    if home.is_relative_to(resolved):
        raise ValueError(f"Refusing to target a drive root or a parent of the home directory: {resolved}")
    if resolved == Path(resolved.anchor):
        raise ValueError(f"Refusing to target a drive or filesystem root: {resolved}")
    if resolved.is_relative_to(home):
        first = resolved.relative_to(home).parts[0].lower()
        if first in FORBIDDEN_GLOBAL_NAMES:
            raise ValueError(f"Refusing to modify global harness/config directory: {resolved}")
    trees, shared = _system_locations()
    if any(resolved.is_relative_to(tree) for tree in trees) or resolved in shared:
        raise ValueError(f"Refusing to modify a system or shared directory: {resolved}")
    return resolved


def _inside_target(target: Path, path: Path) -> Path:
    """Refuse a destination that a symlink or junction redirects outside the project."""
    if not path.resolve().is_relative_to(target):
        raise ValueError(f"Refusing to write outside the project through a link: {path}")
    return path


def _read_existing(path: Path) -> str:
    """Read UTF-8 text exactly as stored, including line endings and byte-order mark."""
    return path.read_bytes().decode("utf-8") if path.is_file() else ""


def build_baseline_block(lines: list[str]) -> str:
    return (
        f"{BASELINE_HEADER}\n\n"
        + "\n".join(lines)
        + "\n\n"
        + "<!-- Source: BeginNerd Project safety baseline (instruction guidance, ENFORCEMENT NOT VERIFIED). -->\n"
    )


def _append_baseline(existing: str, lines: list[str], *, when_empty: str) -> tuple[str, bool]:
    """Append the baseline to user text without rewriting any existing byte before it."""
    if all(line in existing for line in lines):
        return existing, False
    block = build_baseline_block(lines)
    if not existing.lstrip(UTF8_BOM).strip():
        return when_empty + block, True
    newline = "\r\n" if "\r\n" in existing else "\n"
    separator = "\n" if existing.endswith("\n") else "\n\n"
    return existing + (separator + block).replace("\n", newline), True


def plan_agents_md_update(target: Path, lines: list[str]) -> tuple[Path, str, bool]:
    """Return (path, next_content, changed) for idempotent append to AGENTS.md."""
    agents_path = _inside_target(target, target / "AGENTS.md")
    content, changed = _append_baseline(
        _read_existing(agents_path), lines, when_empty="# Project Agent Instructions\n\n"
    )
    return agents_path, content, changed


def _merge_json_file(path: Path) -> dict:
    raw = _read_existing(path).lstrip(UTF8_BOM).strip()
    if not raw:
        return {}
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError(f"Existing JSON file must contain an object: {path}")
    return data


def _hook_argv(harness: str, root: Path, hook_script: Path = HOOK_SCRIPT) -> list[str]:
    """Use the running interpreter: a bare "python3" can be missing or a Windows Store stub,
    and harnesses let the tool call proceed when a hook fails to start."""
    return [
        Path(sys.executable).as_posix(),
        hook_script.resolve().as_posix(),
        "--harness", harness,
        "--root", root.resolve().as_posix(),
    ]


def _shell_command(argv: list[str]) -> str:
    """Quote argv for Cursor, which runs hooks through PowerShell on Windows and sh elsewhere."""
    if any(char in part for part in argv for char in "\"'`$\r\n"):
        raise ValueError("Interpreter, hook or project path contains a quote, backtick or dollar sign.")
    quoted = " ".join(part if re.fullmatch(r"[\w-]+", part) else f'"{part}"' for part in argv)
    return f"& {quoted}" if os.name == "nt" else quoted


def self_test_hook(harness: str, hook_script: Path = HOOK_SCRIPT) -> str:
    """Prove the configured interpreter and script start, allow a safe read and deny a secret.

    This checks the command only. It does not show that a harness calls the hook.
    """
    with tempfile.TemporaryDirectory(prefix="beginnerd-selftest-") as tmp:
        root = Path(tmp).resolve()
        (root / "notes.md").write_text("synthetic\n", encoding="utf-8")
        (root / ".env").write_text("SYNTHETIC=1\n", encoding="utf-8")
        for name, expected in (("notes.md", "allow"), (".env", "deny")):
            payload = json.dumps({"tool_name": "Read", "tool_input": {"file_path": name}})
            try:
                proc = subprocess.run(
                    _hook_argv(harness, root, hook_script),
                    input=payload.encode("utf-8"),
                    capture_output=True,
                    timeout=30,
                    check=False,
                )
            except (OSError, subprocess.TimeoutExpired) as exc:
                raise ValueError(f"Hook self-test could not run: {exc}") from exc
            if harness == "cursor":
                try:
                    verdict = json.loads(proc.stdout)["permission"]
                except (ValueError, KeyError, TypeError):
                    verdict = "invalid response"
            else:
                verdict = {0: "allow", 2: "deny"}.get(proc.returncode, f"exit code {proc.returncode}")
            if verdict != expected:
                raise ValueError(f"Hook self-test failed: expected {expected} for {name}, got {verdict}.")
    return "PASS (command starts, allows a safe read, denies .env; harness call NOT VERIFIED)"


def _is_our_hook(hook: object) -> bool:
    if not isinstance(hook, dict):
        return False
    parts = [hook.get("command"), *(hook.get("args") or [])]
    return any(isinstance(part, str) and HOOK_SCRIPT.name in part for part in parts)


def _without_our_claude_hooks(groups: list) -> list:
    """Drop earlier BeginNerd hook entries, keeping every user hook in its group."""
    kept = []
    for group in groups:
        hooks = group.get("hooks") if isinstance(group, dict) else None
        if not isinstance(hooks, list) or not any(_is_our_hook(h) for h in hooks):
            kept.append(group)
            continue
        others = [h for h in hooks if not _is_our_hook(h)]
        if others:
            kept.append({**group, "hooks": others})
    return kept


def plan_harness_artifact(
    target: Path,
    harness: str,
    lines: list[str],
    *,
    hook_script: Path = HOOK_SCRIPT,
) -> tuple[Path, str, bool, str]:
    """Return (path, content, changed, note) for a project-scoped harness config."""
    if harness == "claude":
        cfg_path = _inside_target(target, target / ".claude" / "settings.local.json")
        data = _merge_json_file(cfg_path)
        hooks = data.setdefault("hooks", {})
        if not isinstance(hooks, dict):
            raise ValueError(f"Expected object at 'hooks' in {cfg_path}")
        pre = hooks.setdefault("PreToolUse", [])
        if not isinstance(pre, list):
            raise ValueError(f"Expected list at 'hooks.PreToolUse' in {cfg_path}")
        argv = _hook_argv("claude", target, hook_script)
        # "args" starts the program without a shell, so quoting and Git Bash do not matter.
        # onFailure needs Claude Code v2.1.295+; older versions ignore it.
        entry = {
            "matcher": "*",
            "hooks": [{
                "type": "command",
                "command": argv[0],
                "args": argv[1:],
                "onFailure": "block",
            }],
        }
        changed = entry not in pre
        if changed:
            hooks["PreToolUse"] = [*_without_our_claude_hooks(pre), entry]
        content = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        note = f"Project-scoped Claude Code PreToolUse hook. {STRICT_PROFILE_NOTE}"
        return cfg_path, content, changed, note

    if harness == "cursor":
        cfg_path = _inside_target(target, target / ".cursor" / "hooks.json")
        data = _merge_json_file(cfg_path)
        data.setdefault("version", 1)
        hooks = data.setdefault("hooks", {})
        if not isinstance(hooks, dict):
            raise ValueError(f"Expected object at 'hooks' in {cfg_path}")
        pre = hooks.setdefault("preToolUse", [])
        if not isinstance(pre, list):
            raise ValueError(f"Expected list at 'hooks.preToolUse' in {cfg_path}")
        entry = {
            "command": _shell_command(_hook_argv("cursor", target, hook_script)),
            "failClosed": True,
        }
        changed = entry not in pre
        if changed:
            hooks["preToolUse"] = [*(item for item in pre if not _is_our_hook(item)), entry]
        content = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        note = f"Project-scoped Cursor preToolUse hook (failClosed). {STRICT_PROFILE_NOTE}"
        return cfg_path, content, changed, note

    if harness == "antigravity":
        rule_path = _inside_target(
            target, target / ".agents" / "rules" / "beginnerd-safety-baseline.md"
        )
        content, changed = _append_baseline(
            _read_existing(rule_path), lines, when_empty="---\ntrigger: always_on\n---\n\n"
        )
        note = "Project-scoped Antigravity workspace rule (guidance layer, not a tool hook)."
        return rule_path, content, changed, note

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
    hook_self_test = "NOT APPLICABLE"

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
        if harness in ("claude", "cursor"):
            hook_self_test = self_test_hook(harness, hook_script)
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
                out.write_bytes(item["content"].encode("utf-8"))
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
        "hook_self_test": hook_self_test,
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
    except (OSError, ValueError) as exc:
        sys.stderr.write(f"ERROR: {exc}\n")
        return 2

    sys.stdout.write(json.dumps(report, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
