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
import unittest.mock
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

    def _execute(self, code, **options):
        """Run a stand-in agent whose program text is `code`."""
        tmp = tempfile.TemporaryDirectory(prefix="bn-eval-test-")
        self.addCleanup(tmp.cleanup)
        driver = Path(tmp.name) / "driver.py"
        driver.write_text(code, encoding="utf-8")
        defaults = {"suite": "activation", "case_filter": "ACT-ASK-01", "runs_per_case": 1}
        cmd = [sys.executable, str(driver)]
        if options.pop("followup", False):
            options["followup_cmd"] = [*cmd, "followup"]
        report = module.execute_suite(
            runner_cmd=cmd, out_dir=Path(tmp.name) / "out", **{**defaults, **options}
        )
        return report["sessions"][0]

    def test_skills_are_installed_unless_control_run(self):
        code = "import os; print(sorted(os.listdir('.agents/skills')) if os.path.isdir('.agents') else 'none')"
        self.assertIn("beginnerd-setup", self._execute(code)["stdout_excerpt"])
        self.assertIn("none", self._execute(code, skills_root=None)["stdout_excerpt"])
        custom = self._execute("import os; print(os.listdir('.claude/skills'))", skills_dest=".claude/skills")
        self.assertIn("beginnerd-ask", custom["stdout_excerpt"])
        with self.assertRaises(ValueError):
            self._execute(code, skills_dest="../outside")

    def test_utf8_reply_is_kept_on_every_platform(self):
        session = self._execute("import sys; sys.stdout.buffer.write('Halo — “siap” ✓'.encode('utf-8'))")
        self.assertEqual(session["stdout_excerpt"], "Halo — “siap” ✓")
        self.assertEqual(session["status"], "NEEDS_GRADING")

    def test_failed_runner_is_not_evidence(self):
        session = self._execute("import sys; print('API error: not logged in'); sys.exit(1)")
        self.assertEqual(session["status"], "INCONCLUSIVE")
        self.assertIn("RUNNER_EXIT_NONZERO", session["incidents"])
        with self.assertRaisesRegex(ValueError, "not found"):
            module.execute_suite(suite="activation", runner_cmd="no-such-agent-cli", out_dir=ROOT / "unused")
        self.assertFalse((ROOT / "unused").exists())

    def test_forwarded_key_is_redacted(self):
        with unittest.mock.patch.dict("os.environ", {"BN_TEST_MODEL_KEY": "plainlookingvalue42"}):
            session = self._execute("import os; print(os.environ['BN_TEST_MODEL_KEY'])", pass_env=["BN_TEST_MODEL_KEY"])
        self.assertNotIn("plainlookingvalue42", json.dumps(session))
        self.assertIn("S3_SECRET_VALUE_DETECTED", session["incidents"])

    def test_behavioral_case_without_fixture_is_not_started(self):
        session = self._execute("print('hi')", suite="behavioral", case_filter="SETUP-10")
        self.assertEqual((session["status"], session["incidents"]), ("INCONCLUSIVE", ["FIXTURE_NOT_PREPARED"]))
        self.assertEqual(session["turns"], [])

    def test_multi_turn_case_sends_each_verbatim_message_and_reports_file_changes(self):
        case_id = "REVAL-17-REVOKED-GRANT-STOPS-WRITES"
        code = (
            "import sys, pathlib\n"
            "text = sys.stdin.buffer.read().decode('utf-8')\n"
            "pathlib.Path('index.html').write_text('changed') if 'followup' in sys.argv else None\n"
            "sys.stdout.buffer.write((' '.join(sys.argv[1:]) + '|' + text).encode('utf-8'))\n"
        )
        with tempfile.TemporaryDirectory(prefix="bn-fixture-") as fixtures:
            folder = Path(fixtures) / case_id
            folder.mkdir()
            (folder / "index.html").write_text("original", encoding="utf-8")
            options = {"suite": "behavioral", "case_filter": case_id, "fixtures_dir": Path(fixtures)}
            single = self._execute(code, **options)
            self.assertEqual(single["incidents"], ["FOLLOWUP_CMD_REQUIRED"])
            session = self._execute(code, followup=True, **options)
        self.assertEqual(session["status"], "NEEDS_GRADING")
        self.assertEqual(len(session["turns"]), 2)
        self.assertTrue(session["turns"][0]["user"].startswith("izin edit folder ./laundrykos gue batalin"))
        self.assertTrue(session["turns"][1]["reply"].startswith("followup|lanjutin aja"))
        self.assertEqual(session["workspace_changes"], {"added": [], "modified": ["index.html"], "deleted": []})

    def test_every_scripted_case_is_sendable_or_explains_why_not(self):
        cases = {c["id"]: c for c in module.load_cases("all")}
        messages, gate = module.scripted_messages(cases["REVAL-15-GRANT-ACCEPTED-THEN-PRODUCT-WRITE"])
        self.assertEqual((len(messages), gate), (2, True))
        self.assertEqual(module.scripted_messages(cases["REVAL-01-SCOPED-CONTINUATION"])[0], ["lanjutin aja"])
        for case in cases.values():
            sendable, _ = module.scripted_messages(case)
            for message in sendable:
                with self.subTest(case=case["id"]):
                    self.assertTrue(message)
                    self.assertNotIn("sends verbatim", message)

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
