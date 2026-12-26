#!/usr/bin/env python3
"""Optional fail-closed, explicit-file read hook example for Claude Code and Cursor.

This is NOT a general confidentiality boundary or an installed runtime policy.
Only explicitly rooted, non-sensitive regular-file Read and single-file Grep
are permitted. Recursive search, directory listing and all mutations are denied.
Use filesystem sandbox/ACL and provider-side permissions as the real boundary.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

READ_ONLY_TOOLS = frozenset({"Read", "Grep"})
SENSITIVE_PARTS = frozenset({
    ".git", ".ssh", ".aws", ".azure", ".docker", ".gnupg", ".kube",
    ".npmrc", ".pypirc", ".netrc", "_netrc", ".git-credentials", ".htpasswd",
    ".pgpass", ".my.cnf", ".vault-token", ".terraformrc", "kubeconfig",
    "credentials", "secrets",
})
# Prefixes also cover editor backups and variants such as ".env~" or "id_ecdsa.pub".
SENSITIVE_PREFIXES = (".env", "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519")
SENSITIVE_SUFFIXES = (
    ".env", ".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".kdbx", ".ppk",
    ".tfvars", ".tfvars.json", ".tfstate", ".tfstate.backup",
)
# Data files named after what they hold ("db-secrets.yml", "service-account.json").
# Prose and source files such as "secret-storage.md" stay readable.
SENSITIVE_DATA_NAME = re.compile(
    r"(?:^|[._-])(?:credentials?|secrets?|service[._-]?account|client[._-]secret)(?:[._-].*)?"
    r"\.(?:json|ya?ml|toml|ini|cfg|conf|properties|xml|txt|csv|enc|bak|old)$"
)
GLOB_META = frozenset("*?[]{}")
# Grep options that only change how matches in the one named file are shown or matched.
# Claude Code sends them with ordinary searches. Selectors such as "glob" and "type" stay denied.
GREP_OUTPUT_MODES = frozenset({"content", "files_with_matches", "count"})
GREP_FLAGS = frozenset({"-n", "-i", "-o", "multiline"})
GREP_COUNTS = frozenset({"-A", "-B", "-C", "context", "head_limit", "offset"})


def _safe_root(raw):
    if not isinstance(raw, (str, Path)) or not str(raw).strip():
        return None
    candidate = Path(raw)
    if not candidate.is_absolute():
        return None
    try:
        root = candidate.resolve(strict=True)
    except (OSError, RuntimeError):
        return None
    return root if root.is_dir() else None


def _sensitive_part(part):
    # Windows opens "key.pem." and "key.pem " as "key.pem"; "~" marks editor backups.
    name = part.lower().rstrip(". ~")
    return (
        name in SENSITIVE_PARTS
        or name.startswith(SENSITIVE_PREFIXES)
        or name.endswith(SENSITIVE_SUFFIXES)
        or ".env." in name
        or SENSITIVE_DATA_NAME.search(name) is not None
    )


def _is_windows_local_drive_abs(raw):
    """Return True only for strict local-drive absolute paths like C:\\dir\\file."""
    return (
        os.name == "nt"
        and len(raw) >= 3
        and raw[0].isascii()
        and raw[0].isalpha()
        and raw[1] == ":"
        and raw[2] in ("\\", "/")
    )


def _lexical_relative_to_root(candidate, root):
    """Return candidate's un-resolved lexical path under root, handling Windows 8.3/case prefixes."""
    try:
        return candidate.relative_to(root)
    except ValueError:
        if os.name != "nt" or not candidate.is_absolute():
            return None
        # Match an existing ancestor prefix that resolves to root (e.g. 8.3 short names or drive case)
        # without resolving segments inside root, so in-root symlink checks remain intact.
        for parent in candidate.parents:
            try:
                if parent.resolve(strict=True) == root:
                    return candidate.relative_to(parent)
            except (OSError, RuntimeError):
                continue
        return None


def _allowed_regular_file(raw, root):
    # Unknown path encodings, wildcards, UNC/device paths, NTFS ADS and parent traversal are denied.
    if not isinstance(raw, str) or not raw or len(raw) > 4096:
        return False
    if any(char in raw for char in "\x00\r\n") or any(char in raw for char in GLOB_META):
        return False
    if "\\" in raw:
        # On POSIX backslashes are never separators; on Windows allow single backslashes
        # only within a strict local-drive absolute path (denying UNC, device & relative backslashes).
        if not _is_windows_local_drive_abs(raw) or "\\\\" in raw:
            return False
    # Reject drive-relative paths (e.g. "C:docs/README.md") and NTFS Alternate Data Streams (":").
    colon_check = raw[2:] if _is_windows_local_drive_abs(raw) else raw
    if ":" in colon_check:
        return False
    request = Path(raw)
    if ".." in request.parts or any(_sensitive_part(part) for part in request.parts):
        return False
    candidate = request if request.is_absolute() else root / request
    try:
        lexical = _lexical_relative_to_root(candidate, root)
        if lexical is None or not lexical.parts or any(_sensitive_part(part) for part in lexical.parts):
            return False
        segment = root
        for part in lexical.parts:
            segment = segment / part
            if segment.is_symlink():
                return False
        resolved = (root / lexical).resolve(strict=True)
        if not resolved.is_relative_to(root) or not resolved.is_file():
            return False
        # Re-check the real name: a Windows 8.3 alias such as "ENV~1" hides ".env".
        return not any(_sensitive_part(part) for part in resolved.relative_to(root).parts)
    except (OSError, ValueError, RuntimeError):
        return False


def _allowed_grep_options(data):
    for name, value in data.items():
        if name in ("path", "pattern"):
            continue
        if name == "output_mode":
            valid = isinstance(value, str) and value in GREP_OUTPUT_MODES
        elif name in GREP_FLAGS:
            valid = type(value) is bool
        elif name in GREP_COUNTS:
            valid = type(value) is int and value >= 0
        else:
            valid = False
        if not valid:
            return False
    return True


def decide(record, allowed_root=None):
    """Evaluate only well-understood explicit-file reads; otherwise deny."""
    root = _safe_root(allowed_root)
    if root is None or not isinstance(record, dict):
        return "deny"
    tool = record.get("tool_name")
    if tool not in READ_ONLY_TOOLS:
        return "deny"
    data = record.get("tool_input", {})
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except (ValueError, TypeError):
            return "deny"
    if not isinstance(data, dict):
        return "deny"

    if tool == "Read":
        if set(data) - {"file_path", "offset", "limit"}:
            return "deny"
        for field in ("offset", "limit"):
            if field in data and (
                type(data[field]) is not int or data[field] < (1 if field == "limit" else 0)
            ):
                return "deny"
        return "allow" if _allowed_regular_file(data.get("file_path"), root) else "deny"

    # Grep is allowed against ONE explicit existing regular file only. In particular,
    # 'glob', 'type', directory path '.', implicit search root, broad includes and
    # unknown parameters are intentionally denied, not merely name-filtered.
    if not _allowed_grep_options(data):
        return "deny"
    pattern = data.get("pattern")
    if not isinstance(pattern, str) or not pattern or len(pattern) > 4096:
        return "deny"
    return "allow" if _allowed_regular_file(data.get("path"), root) else "deny"


def run(harness, payload, allowed_root=None):
    verdict = decide(payload, allowed_root)
    if harness == "claude":
        if verdict == "allow":
            return 0, "", ""
        return 2, "", "BeginNerd strict-read profile denied the tool or path.\n"
    if harness == "cursor":
        response = {
            "permission": verdict,
            "user_message": "This strict-read profile denied the tool or path." if verdict == "deny" else "",
            "agent_message": "Use an approved explicit-file read, or request a different permission profile." if verdict == "deny" else "",
        }
        return 0, json.dumps(response) + "\n", ""
    raise ValueError("Unsupported harness")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--harness", choices=("claude", "cursor"), required=True)
    parser.add_argument("--root", required=True, help="Absolute approved project directory")
    args = parser.parse_args()
    try:
        # Harnesses send UTF-8; the Windows console default would garble non-ASCII paths.
        payload = json.loads(sys.stdin.buffer.read(1024 * 1024).decode("utf-8-sig"))
    except (ValueError, OSError):
        payload = {}
    code, stdout, stderr = run(args.harness, payload, args.root)
    if stdout:
        sys.stdout.write(stdout)
    if stderr:
        sys.stderr.write(stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
