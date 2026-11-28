from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tests.helpers import checkpoint_seed, init_repo
from tests.test_sprint005_engines import accepted_bundle, event, plan, prepared_root, task


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = init_repo(Path(self.temp.name) / "repo")

    def tearDown(self):
        self.temp.cleanup()

    def run_cli(self, *args: str, input_text: str | None = None):
        return subprocess.run([sys.executable, "-m", "specforge", *args], cwd=self.root, input=input_text, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False, timeout=20)

    def write_payload(self, payload: dict) -> Path:
        path = self.root / "evaluation-input.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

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

    def test_sprint_transition_cli_previews_by_default_and_applies_only_explicitly(self):
        self.root, commit = prepared_root(Path(self.temp.name) / "sprint-transition")
        sprint = plan(self.root, [task()])
        bundle = accepted_bundle(self.root, commit, sprint)
        transition = event(commit, event_id="EVT-CLI-READY", old="proposed", new="ready", role="product_owner")
        transition["project"] = sprint["project"]
        payload = {**bundle, "event": transition}
        path = self.write_payload(payload)
        preview = self.run_cli("sprint", "transition", "--input", str(path), "--json")
        self.assertEqual(0, preview.returncode, preview.stderr + preview.stdout)
        self.assertEqual("PREVIEW_VALID", json.loads(preview.stdout)["status"])
        self.assertFalse((self.root / ".specforge/records/transitions/EVT-CLI-READY.json").exists())

        applied = self.run_cli("sprint", "transition", "--input", str(path), "--apply", "--json")
        self.assertEqual(0, applied.returncode, applied.stderr + applied.stdout)
        self.assertEqual("APPLIED_LOCAL", json.loads(applied.stdout)["status"])
        self.assertTrue((self.root / ".specforge/records/transitions/EVT-CLI-READY.json").exists())

    def test_sprint_transition_cli_blocks_missing_review_and_unsatisfied_dependencies(self):
        self.root, commit = prepared_root(Path(self.temp.name) / "sprint-transition-blocked")
        sprint = plan(self.root, [task("TASK-ONE", 50, ["TASK-TWO"]), task("TASK-TWO", 50)])
        bundle = accepted_bundle(self.root, commit, sprint)
        ready = event(commit, event_id="EVT-CLI-READY", old="proposed", new="ready", role="product_owner")
        ready["project"] = sprint["project"]
        start = event(commit, event_id="EVT-CLI-START", old="ready", new="in_progress", role="implementer", sequence=2)
        start.update({"project": sprint["project"], "occurred_at": "2026-11-27T00:01:00Z", "actor": {"identity": "Implementer", "role": "implementer"}, "approval_reference": None})
        result = self.run_cli("sprint", "transition", "--input", str(self.write_payload({"sprint_plan": sprint, "transition_events": [ready], "event": start})), "--json")
        self.assertEqual(5, result.returncode, result.stderr + result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual("BLOCKED", report["status"])
        self.assertIn("DEPENDENCIES_UNSATISFIED", {issue.get("code") for issue in report.get("errors", []) if isinstance(issue, dict)})

        review = event(commit, event_id="EVT-CLI-REVIEW", old="in_progress", new="review", role="implementer", sequence=3)
        review.update({"project": sprint["project"], "occurred_at": "2026-11-27T00:02:00Z", "actor": {"identity": "Implementer", "role": "implementer"}, "approval_reference": None})
        accepted = event(commit, event_id="EVT-CLI-ACCEPT", old="review", new="accepted", role="architect", sequence=4)
        accepted.update({"project": sprint["project"], "occurred_at": "2026-11-27T00:03:00Z", "actor": {"identity": "Synthetic reviewer", "role": "architect"}, "approval_reference": None})
        result = self.run_cli("sprint", "transition", "--input", str(self.write_payload({"sprint_plan": sprint, "transition_events": [ready, review], "event": accepted})), "--json")
        self.assertEqual(5, result.returncode, result.stderr + result.stdout)
        self.assertEqual("BLOCKED", json.loads(result.stdout)["status"])

    def test_sprint_next_cli_does_not_accept_a_bare_ready_string(self):
        self.root, commit = prepared_root(Path(self.temp.name) / "sprint-next")
        sprint = plan(self.root, [task()])
        accepted_bundle(self.root, commit, sprint)
        result = self.run_cli("sprint", "next", "--input", str(self.write_payload({"sprint_plan": sprint, "readiness_status": "READY"})), "--json")
        self.assertEqual(5, result.returncode, result.stderr + result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual("BLOCKED", report["status"])
        self.assertEqual("READINESS_UNVERIFIED", report["issues"][0]["code"])

    def test_sprint_status_reconstructs_exact_evidence_and_review_lifecycle_revisions(self):
        self.root, commit = prepared_root(Path(self.temp.name) / "sprint-status")
        sprint = plan(self.root, [task()])
        bundle = accepted_bundle(self.root, commit, sprint)
        evidence_event = event(commit, event_id="EVT-CLI-EVD", old="submitted", new="accepted", role="architect")
        evidence_event.update({"entity_type": "evidence", "entity_id": "EVD-ONE", "project": sprint["project"], "occurred_at": "2026-11-27T00:01:00Z", "actor": {"identity": "Synthetic reviewer", "role": "architect"}, "evidence_refs": [{"id": "EVD-ONE", "revision": 1}], "approval_reference": None})
        review_event = event(commit, event_id="EVT-CLI-REV", old="submitted", new="accepted", role="architect")
        review_event.update({"entity_type": "review", "entity_id": "REV-ONE", "project": sprint["project"], "occurred_at": "2026-11-27T00:02:00Z", "actor": {"identity": "Synthetic reviewer", "role": "architect"}, "evidence_refs": [{"id": "EVD-ONE", "revision": 1}, {"id": "REV-ONE", "revision": 1}], "approval_reference": None})
        path = self.write_payload({**bundle, "transition_events": [evidence_event, review_event]})
        result = self.run_cli("sprint", "status", "--input", str(path), "--json")
        self.assertEqual(0, result.returncode, result.stderr + result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual("accepted", report["effective_states"]["evidence:EVD-ONE@r1"])
        self.assertEqual("accepted", report["effective_states"]["review:REV-ONE@r1"])
        self.assertEqual("VALID", report["evidence_states"]["EVD-ONE@r1"])
        self.assertEqual("VALID", report["review_states"]["REV-ONE@r1"])


if __name__ == "__main__":
    unittest.main()
