"""Offline tests for the opt-in BeginNerd guardrail kit and safety-check routing (P2).

These tests verify local file generation, dry-run safety, global-directory refusal
and routing text. They do NOT prove live harness runtime enforcement.
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "guardrails" / "install_guardrails.py"
spec = importlib.util.spec_from_file_location("beginnerd_install_guardrails", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class InstallableGuardrailKitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="beginnerd-guardkit-")
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name) / "sample-app"
        self.project.mkdir()

    def test_dry_run_writes_nothing_and_discloses_unverified_status(self):
        report = module.run_installer(self.project, harness="claude", apply=False)
        self.assertEqual(report["mode"], "dry-run")
        self.assertEqual(report["written"], [])
        self.assertEqual(report["enforcement_status"], "ENFORCEMENT NOT VERIFIED")
        self.assertFalse((self.project / "AGENTS.md").exists())
        self.assertFalse((self.project / ".claude" / "settings.local.json").exists())

    def test_baseline_append_preserves_existing_agents_md_and_is_idempotent(self):
        agents = self.project / "AGENTS.md"
        agents.write_text("# Custom Rules\n\nKeep code clean.\n", encoding="utf-8")

        first = module.run_installer(self.project, apply=True)
        self.assertEqual(len(first["written"]), 1)
        body = agents.read_text(encoding="utf-8")
        self.assertIn("# Custom Rules", body)
        self.assertIn("Keep code clean.", body)
        for line in module.load_canonical_baseline():
            self.assertIn(line, body)

        second = module.run_installer(self.project, apply=True)
        self.assertEqual(second["written"], [])
        self.assertEqual(agents.read_text(encoding="utf-8"), body)

    def test_claude_and_cursor_configs_merge_without_clobbering_user_keys(self):
        claude_cfg = self.project / ".claude" / "settings.local.json"
        claude_cfg.parent.mkdir(parents=True)
        claude_cfg.write_text(json.dumps({"permissions": {"deny": ["Read(.env)"]}}), encoding="utf-8")

        module.run_installer(self.project, include_baseline=False, harness="claude", apply=True)
        loaded = json.loads(claude_cfg.read_text(encoding="utf-8"))
        self.assertEqual(loaded["permissions"]["deny"], ["Read(.env)"])
        pre = loaded["hooks"]["PreToolUse"]
        self.assertEqual(len(pre), 1)
        hook = pre[0]["hooks"][0]
        self.assertTrue(hook["args"][0].endswith("read_only_hook.py"))
        self.assertEqual(hook["args"][1:4], ["--harness", "claude", "--root"])

        # Re-run must be idempotent
        second = module.run_installer(self.project, include_baseline=False, harness="claude", apply=True)
        self.assertEqual(second["written"], [])

        # Cursor hook
        module.run_installer(self.project, include_baseline=False, harness="cursor", apply=True)
        cursor_cfg = json.loads((self.project / ".cursor" / "hooks.json").read_text(encoding="utf-8"))
        self.assertTrue(cursor_cfg["hooks"]["preToolUse"][0]["failClosed"])
        self.assertIn("--harness cursor", cursor_cfg["hooks"]["preToolUse"][0]["command"])

    def test_antigravity_rule_carries_canonical_baseline_and_unverified_status(self):
        report = module.run_installer(self.project, include_baseline=False, harness="antigravity", apply=True)
        self.assertEqual(report["enforcement_status"], "ENFORCEMENT NOT VERIFIED")
        rule = (self.project / ".agents" / "rules" / "beginnerd-safety-baseline.md").read_text(encoding="utf-8")
        self.assertIn("trigger: always_on", rule)
        for line in module.load_canonical_baseline():
            self.assertIn(line, rule)

    def test_refuses_missing_target_and_home_directory(self):
        with self.assertRaises(ValueError):
            module.validate_project_target(self.project / "does-not-exist")
        with self.assertRaises(ValueError):
            module.validate_project_target(Path.home())

    def test_cli_dry_run_and_apply_exit_codes(self):
        dry = subprocess.run(
            [sys.executable, str(SCRIPT), "--target", str(self.project), "--harness", "claude"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(dry.returncode, 0)
        self.assertEqual(json.loads(dry.stdout)["mode"], "dry-run")
        self.assertFalse((self.project / "AGENTS.md").exists())

        bad = subprocess.run(
            [sys.executable, str(SCRIPT), "--target", str(self.project / "missing")],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(bad.returncode, 2)

    def _installed_claude_hook(self):
        module.run_installer(self.project, include_baseline=False, harness="claude", apply=True)
        cfg = json.loads((self.project / ".claude" / "settings.local.json").read_text(encoding="utf-8"))
        return cfg["hooks"]["PreToolUse"]

    def _run_hook(self, hook, tool, data):
        return subprocess.run(
            [hook["command"], *hook["args"]],
            input=json.dumps({"tool_name": tool, "tool_input": data}, ensure_ascii=False).encode("utf-8"),
            capture_output=True,
            check=False,
        ).returncode

    def test_installed_claude_hook_really_runs_and_covers_every_tool(self):
        """A bare python3 can be a Windows Store stub (exit 49), which lets the call proceed."""
        group = self._installed_claude_hook()[0]
        hook = group["hooks"][0]
        self.assertEqual(group["matcher"], "*")
        self.assertEqual(hook["onFailure"], "block")
        self.assertTrue(Path(hook["command"]).is_absolute())
        (self.project / "notes.md").write_text("ok\n", encoding="utf-8")
        (self.project / "catatan-é.md").write_text("ok\n", encoding="utf-8")
        (self.project / ".env").write_text("SYNTHETIC=1\n", encoding="utf-8")
        for name in ("notes.md", "catatan-é.md"):
            self.assertEqual(self._run_hook(hook, "Read", {"file_path": str(self.project / name)}), 0)
        self.assertEqual(self._run_hook(hook, "Read", {"file_path": str(self.project / ".env")}), 2)
        self.assertEqual(self._run_hook(hook, "Bash", {"command": "cat .env"}), 2)

    def test_reinstall_replaces_old_beginnerd_hook_and_keeps_user_hooks(self):
        cfg = self.project / ".claude" / "settings.local.json"
        cfg.parent.mkdir(parents=True)
        user_hook = {"type": "command", "command": "echo punya-user-é"}
        old_hook = {"type": "command", "command": 'python3 "/old/read_only_hook.py" --harness claude --root "/x"'}
        cfg.write_text(json.dumps({"hooks": {"PreToolUse": [
            {"matcher": "Bash", "hooks": [user_hook, old_hook]},
            {"matcher": "Read|Grep|Glob|LS", "hooks": [old_hook]},
        ]}}), encoding="utf-8")
        groups = self._installed_claude_hook()
        self.assertEqual(groups[0], {"matcher": "Bash", "hooks": [user_hook]})
        self.assertEqual(len(groups), 2)
        self.assertIn("punya-user-é", cfg.read_text(encoding="utf-8"))

    @unittest.skipUnless(os.name == "nt", "Cursor uses PowerShell only on Windows")
    def test_cursor_command_runs_through_powershell_on_windows(self):
        module.run_installer(self.project, include_baseline=False, harness="cursor", apply=True)
        cfg = json.loads((self.project / ".cursor" / "hooks.json").read_text(encoding="utf-8"))
        command = cfg["hooks"]["preToolUse"][0]["command"]
        (self.project / "notes.md").write_text("ok\n", encoding="utf-8")
        for name, verdict in (("notes.md", "allow"), (".env", "deny")):
            payload = json.dumps({"tool_name": "Read", "tool_input": {"file_path": name}})
            out = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command", f"'{payload}' | {command}"],
                capture_output=True, check=False,
            )
            self.assertEqual(json.loads(out.stdout)["permission"], verdict)

    def test_broken_hook_script_is_never_configured(self):
        broken = Path(self.tmp.name) / "broken_hook.py"
        broken.write_text("raise SystemExit(49)\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            module.run_installer(self.project, harness="claude", apply=True, hook_script=broken)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_user_text_line_endings_and_encoding_survive(self):
        agents = self.project / "AGENTS.md"
        for original in (b"# Punya user\r\n\r\nbaris\r\n", b"\xef\xbb\xbf# BOM\n\n\n", b"tanpa akhir baris"):
            with self.subTest(original=original):
                agents.write_bytes(original)
                module.run_installer(self.project, apply=True)
                body = agents.read_bytes()
                self.assertTrue(body.startswith(original))
                if b"\r\n" in original:
                    self.assertEqual(body.count(b"\n"), body.count(b"\r\n"))
        agents.write_bytes(b"caf\xe9\n")
        with self.assertRaises(ValueError):
            module.run_installer(self.project, apply=True)
        self.assertEqual(agents.read_bytes(), b"caf\xe9\n")

    def test_edited_antigravity_rule_is_kept(self):
        rule = self.project / ".agents" / "rules" / "beginnerd-safety-baseline.md"
        rule.parent.mkdir(parents=True)
        rule.write_text("---\ntrigger: manual\n---\n\nAturan user.\n", encoding="utf-8")
        module.run_installer(self.project, include_baseline=False, harness="antigravity", apply=True)
        body = rule.read_text(encoding="utf-8")
        self.assertTrue(body.startswith("---\ntrigger: manual\n---\n\nAturan user.\n"))
        self.assertIn(module.BASELINE_HEADER, body)
        again = module.run_installer(self.project, include_baseline=False, harness="antigravity", apply=True)
        self.assertEqual(again["written"], [])

    def test_refuses_system_and_shared_locations(self):
        targets = [Path(Path.home().anchor), Path.home().parent]
        if os.name == "nt":
            targets += [Path(os.environ["SystemRoot"]), Path(os.environ["SystemRoot"]) / "System32",
                        Path(os.environ["LOCALAPPDATA"]), Path(os.environ["TEMP"])]
        else:
            targets += [Path("/etc"), Path("/usr/bin"), Path("/tmp")]
        for target in targets:
            if target.is_dir():
                with self.subTest(target=target), self.assertRaises(ValueError):
                    module.validate_project_target(target)

    def test_refuses_to_write_through_a_link_outside_the_project(self):
        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()
        try:
            (self.project / ".claude").symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks unsupported")
        with self.assertRaises(ValueError):
            module.run_installer(self.project, harness="claude", apply=True)
        self.assertEqual(list(outside.iterdir()), [])

    def test_ask_routes_project_safety_checks_to_foundation(self):
        routing = (ROOT / "skills/beginnerd-ask/references/routing.md").read_text(encoding="utf-8").lower()
        ask_skill = (ROOT / "skills/beginnerd-ask/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("exposed secrets, credentials or safety risks", routing)
        self.assertIn("beginnerd-foundation", routing)
        self.assertIn("safe to continue", ask_skill)
        self.assertIn("route remediation or baseline setup to beginnerd-foundation", ask_skill)


if __name__ == "__main__":
    unittest.main()
