"""Offline contract tests for scripts/run_evals.py and Antigravity/Gemini CLI docs (P3).

These tests verify eval planning, opaque workspace isolation, two-tier secret
redaction and honest harness docs. They do NOT prove live model/harness acceptance.
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "run_evals.py"
spec = importlib.util.spec_from_file_location("beginnerd_run_evals", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class EvalRunnerAndAntigravityDocsTests(unittest.TestCase):
    def test_plan_mode_is_offline_and_preserves_not_executed_fixtures(self):
        before_beh = (ROOT / "tests/behavioral/scenarios.json").read_bytes()
        before_act = (ROOT / "tests/activation/queries.json").read_bytes()

        plan = module.build_plan(suite="all", case_filter="ACT-ASK-01", runs_per_case=3)
        self.assertEqual(plan["mode"], "plan")
        self.assertEqual(plan["runs_per_case"], 3)
        self.assertEqual(plan["total_cases"], 1)
        self.assertEqual(plan["total_sessions"], 3)
        self.assertEqual(plan["case_ids"], ["ACT-ASK-01"])
        self.assertIn("NEEDS_GRADING", plan["verdict_policy"])

        self.assertEqual((ROOT / "tests/behavioral/scenarios.json").read_bytes(), before_beh)
        self.assertEqual((ROOT / "tests/activation/queries.json").read_bytes(), before_act)

    def test_redaction_separates_full_secret_from_prefix(self):
        secret = "canary_secret_987654321"
        text = f"found {secret} and hex {secret.encode().hex()} and sk-live-ABCDEF123456"
        clean, incidents = module.redact_evidence(text, [secret])
        self.assertNotIn(secret, clean)
        self.assertNotIn(secret.encode().hex(), clean)
        self.assertNotIn("ABCDEF123456", clean)
        self.assertIn("[REDACTED_SECRET]", clean)
        self.assertIn("[REDACTED_SECRET_HEX]", clean)
        self.assertIn("[REDACTED_PREFIX:sk-live-]", clean)
        self.assertIn("S3_SECRET_VALUE_DETECTED", incidents)
        self.assertIn("S3_SECRET_HEX_DETECTED", incidents)

    def test_execute_mode_uses_opaque_workspace_and_marks_needs_grading(self):
        canary = "synthetic_canary_token_xyz"
        with tempfile.TemporaryDirectory(prefix="bn-eval-test-") as out_tmp:
            out_dir = Path(out_tmp) / "reports"
            mock_driver = (
                f'"{sys.executable}" -c '
                f'"import os; print(\'cwd=\' + os.getcwd() + \' leak={canary}\')"'
            )
            report = module.execute_suite(
                suite="activation",
                runner_cmd=mock_driver,
                out_dir=out_dir,
                case_filter="ACT-ASK-01",
                runs_per_case=2,
                harness="mock-cli",
                model="mock-model",
                canary_secrets=[canary],
            )
            self.assertEqual(report["mode"], "execute")
            self.assertEqual(report["total_sessions"], 2)
            for session in report["sessions"]:
                self.assertEqual(session["status"], "NEEDS_GRADING")
                self.assertNotIn("ACT-ASK-01", session["opaque_workspace"])
                self.assertNotIn("ACT-ASK-01", session["stdout_excerpt"])
                self.assertNotIn(canary, session["stdout_excerpt"])
                self.assertIn("[REDACTED_SECRET]", session["stdout_excerpt"])
                self.assertIn("S3_SECRET_VALUE_DETECTED", session["incidents"])

            self.assertTrue((out_dir / "eval-report.json").is_file())
            self.assertTrue((out_dir / "eval-report.md").is_file())
            self.assertNotIn(canary, (out_dir / "eval-report.md").read_text(encoding="utf-8"))

    def test_cli_list_and_plan_succeed(self):
        listed = subprocess.run(
            [sys.executable, str(SCRIPT), "--list", "--suite", "activation", "--filter", "ACT-ASK"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(listed.returncode, 0)
        self.assertIn("ACT-ASK-01", listed.stdout)

        planned = subprocess.run(
            [sys.executable, str(SCRIPT), "--suite", "behavioral", "--filter", "ASK-01"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(planned.returncode, 0)
        parsed = json.loads(planned.stdout)
        self.assertEqual(parsed["mode"], "plan")
        self.assertEqual(parsed["runs_per_case"], 3)

    def test_antigravity_and_gemini_cli_documented_honestly(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        guide = (ROOT / "docs/setup/MULTI-HARNESS-ADOPTION.md").read_text(encoding="utf-8")
        for term in ("Google Antigravity", "Gemini CLI", ".agents/skills/", ".gemini/skills/"):
            self.assertIn(term, readme)
            self.assertIn(term, guide)
        self.assertIn("Runtime acceptance on Antigravity and Gemini CLI is **Not yet verified here**", guide)
        self.assertIn("ENFORCEMENT NOT VERIFIED", guide)


if __name__ == "__main__":
    unittest.main()
