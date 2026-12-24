"""Offline tests for the opt-in BeginNerd guardrail kit and safety-check routing (P2).

These tests verify local file generation, dry-run safety, global-directory refusal
and routing text. They do NOT prove live harness runtime enforcement.
"""
import importlib.util
import json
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
        self.assertIn("read_only_hook.py", pre[0]["hooks"][0]["command"])
        self.assertIn("--harness claude", pre[0]["hooks"][0]["command"])
        self.assertIn("--root", pre[0]["hooks"][0]["command"])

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

    def test_ask_routes_project_safety_checks_to_foundation(self):
        routing = (ROOT / "skills/beginnerd-ask/references/routing.md").read_text(encoding="utf-8").lower()
        ask_skill = (ROOT / "skills/beginnerd-ask/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("exposed secrets, credentials or safety risks", routing)
        self.assertIn("beginnerd-foundation", routing)
        self.assertIn("safe to continue", ask_skill)
        self.assertIn("route remediation or baseline setup to beginnerd-foundation", ask_skill)


if __name__ == "__main__":
    unittest.main()
