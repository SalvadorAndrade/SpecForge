from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tests.helpers import checkpoint_seed, init_repo


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = init_repo(Path(self.temp.name) / "repo")

    def tearDown(self):
        self.temp.cleanup()

    def run_cli(self, *args: str, input_text: str | None = None):
        return subprocess.run([sys.executable, "-m", "specforge", *args], cwd=self.root, input=input_text, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False, timeout=20)

    def test_version_and_help(self):
        version = self.run_cli("--version")
        help_result = self.run_cli("--help")
        self.assertEqual(0, version.returncode)
        self.assertIn("0.0.1.dev0", version.stdout)
        self.assertEqual(0, help_result.returncode)
        for command in ("checkpoint", "restore", "handoff", "context-audit"):
            self.assertIn(command, help_result.stdout)

    def test_invalid_command_has_stable_usage_error(self):
        result = self.run_cli("not-a-command")
        self.assertEqual(2, result.returncode)
        self.assertIn("usage:", result.stderr)

    def test_context_status_is_read_only_when_checkpoint_missing(self):
        result = self.run_cli("context", "status", "--json")
        self.assertEqual(5, result.returncode)
        report = json.loads(result.stdout)
        self.assertEqual("BLOCKED", report["status"])
        self.assertFalse((self.root / ".specforge").exists())

    def test_checkpoint_command_validates_seed_and_persists(self):
        seed = json.dumps(checkpoint_seed())
        result = self.run_cli("checkpoint", "--input", "-", "--json", input_text=seed)
        self.assertEqual(0, result.returncode, result.stderr + result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual("SAVED_LOCAL", report["status"])
        self.assertFalse(report["commit_push_performed"])
        self.assertTrue((self.root / report["historical_path"]).exists())
        self.assertTrue((self.root / report["current_pointer"]).exists())

    def test_invalid_checkpoint_seed_has_no_persistence_side_effect(self):
        seed = checkpoint_seed()
        seed["objective"] = "   "
        result = self.run_cli("checkpoint", "--input", "-", "--json", input_text=json.dumps(seed))
        self.assertEqual(6, result.returncode)
        report = json.loads(result.stdout)
        self.assertEqual("BLOCKED", report["status"])
        self.assertFalse((self.root / ".specforge").exists())

    def test_restore_and_audit_commands_report_missing_context(self):
        restore = self.run_cli("restore", "--json")
        audit = self.run_cli("context-audit", "--json")
        self.assertEqual(5, restore.returncode)
        self.assertEqual(5, audit.returncode)
        self.assertEqual("BLOCKED", json.loads(restore.stdout)["status"])
        self.assertEqual("BLOCKED", json.loads(audit.stdout)["status"])

    def test_sprint004_advisor_commands_preserve_structured_contracts(self):
        fixtures = Path(__file__).parent / "fixtures" / "sprint-004"
        stack = self.run_cli("advise", "stack", "--input", str(fixtures / "fixture-a-stack.json"), "--json")
        cicd = self.run_cli("cicd", "estimate", "--input", str(fixtures / "cicd-shared-quota.json"), "--json")
        ai = self.run_cli("ai", "plan", "--input", str(fixtures / "ai-bounded-plan.json"), "--json")
        self.assertEqual(0, stack.returncode, stack.stderr)
        self.assertEqual("RECOMMENDED", json.loads(stack.stdout)["status"])
        self.assertEqual(3, cicd.returncode, cicd.stderr)
        self.assertEqual("NEEDS_REVIEW", json.loads(cicd.stdout)["status"])
        self.assertEqual(3, ai.returncode, ai.stderr)
        self.assertEqual("NEEDS_REVIEW", json.loads(ai.stdout)["status"])

    def test_all_sprint004_command_families_are_invocable(self):
        fixtures = Path(__file__).parent / "fixtures" / "sprint-004"
        results = [
            self.run_cli("advise", "stack", "--input", str(fixtures / "fixture-a-stack.json"), "--json"),
            self.run_cli("advise", "deployment", "--input", str(fixtures / "deployment-not-applicable.json"), "--json"),
            self.run_cli("cicd", "estimate", "--input", str(fixtures / "cicd-shared-quota.json"), "--json"),
            self.run_cli("cicd", "audit", "--input", str(fixtures / "cicd-shared-quota.json"), "--json"),
            self.run_cli("ai", "plan", "--input", str(fixtures / "ai-bounded-plan.json"), "--json"),
        ]
        self.assertEqual([0, 0, 3, 3, 3], [result.returncode for result in results], [result.stderr for result in results])
        for result in results:
            self.assertIn("status", json.loads(result.stdout))
        for command in ("stack", "deployment", "starter", "architecture"):
            help_result = self.run_cli("advise", command, "--help")
            self.assertEqual(0, help_result.returncode, help_result.stderr)
            self.assertIn("--input", help_result.stdout)

    def test_sprint005_command_families_expose_structured_inputs_and_explicit_apply(self):
        commands = [
            ("spec", "validate"), ("trace", "audit"), ("sprint", "validate"),
            ("sprint", "status"), ("sprint", "next"), ("sprint", "transition"),
            ("evidence", "validate"), ("progress",), ("readiness", "evaluate"),
        ]
        for command in commands:
            with self.subTest(command=command):
                result = self.run_cli(*command, "--help")
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertIn("--input", result.stdout)
                if command == ("sprint", "transition"):
                    self.assertIn("--apply", result.stdout)
                elif command[0] == "sprint":
                    self.assertNotIn("--apply", result.stdout)


if __name__ == "__main__":
    unittest.main()
