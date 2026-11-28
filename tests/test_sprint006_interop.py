from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from specforge import interop
from specforge.contracts import packaged_schema, validate
from specforge.context.handoff import create_handoff
from specforge.interop import (
    adapter_audit, adapter_plan, describe_agent, evaluate_mcp, list_mcp,
    mcp_plan, recommend_skills, validate_skills,
)
from tests.test_context_engine import handoff_seed
from tests.helpers import git, init_repo, save_checkpoint

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/sprint-006"


def fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class Sprint006InteropTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "repo"
        self.root.mkdir()
        shutil.copytree(ROOT / "skills/core", self.root / "skills/core")

    def tearDown(self):
        self.temp.cleanup()

    def test_fourteen_canonical_skills_validate_and_hash(self):
        report = validate_skills(ROOT)
        self.assertEqual("VALID", report["status"], report["issues"])
        self.assertEqual(14, report["count"])

    def test_malformed_frontmatter_is_rejected(self):
        target = self.root / "skills/core/sample/SKILL.md"
        target.parent.mkdir()
        target.write_text('---\nname: sample\ndescription: >\n  unsupported\nextra: true\n---\nbody\n', encoding="utf-8")
        _, _, errors = interop._frontmatter(target)
        self.assertTrue(errors)

    def test_duplicate_registry_id_and_dependency_cycle_are_rejected(self):
        registry = json.loads(json.dumps(interop._catalog("skills-registry.v1.json")))
        registry["skills"][0]["dependencies"] = [registry["skills"][1]["id"]]
        registry["skills"][1]["dependencies"] = [registry["skills"][0]["id"]]
        registry["skills"].append(dict(registry["skills"][0]))
        with patch.object(interop, "_catalog", return_value=registry):
            report = validate_skills(ROOT)
        self.assertEqual("INVALID", report["status"])
        self.assertTrue(any("duplicate skill id" in issue for issue in report["issues"]))
        self.assertTrue(any("cyclic skill dependency" in issue for issue in report["issues"]))

    def test_projection_never_overwrites_custom_skill(self):
        record = fixture("fixture-d-adapter-conflicts.json")
        custom = self.root / ".agents/skills/specforge-restore/SKILL.md"
        custom.parent.mkdir(parents=True)
        custom.write_text(record["existing_content"], encoding="utf-8")
        before = custom.read_bytes()
        plan = adapter_plan(self.root, "codex")
        self.assertEqual("CONFLICT", plan["status"])
        self.assertEqual("CUSTOM", next(item for item in plan["files"] if item["destination"].endswith("specforge-restore/SKILL.md"))["state"])
        self.assertEqual(before, custom.read_bytes())
        self.assertFalse(plan["write_performed"])

    def test_projection_rejects_symlink_escape(self):
        outside = Path(self.temp.name) / "outside"
        outside.mkdir()
        parent = self.root / ".agents/skills"
        parent.mkdir(parents=True)
        (parent / "specforge-restore").symlink_to(outside, target_is_directory=True)
        plan = adapter_plan(self.root, "codex")
        self.assertEqual("CONFLICT", plan["status"])
        states = [item["state"] for item in plan["files"]]
        self.assertIn("UNSAFE", states)

    def test_need_based_selection_does_not_force_mcp_or_external_install(self):
        request = fixture("fixture-a-saas-ui.json")
        report = recommend_skills(ROOT, request)
        self.assertEqual([], validate(packaged_schema("skill-selection-result.schema.json"), report))
        ids = {item["id"] for item in report["recommendations"]}
        self.assertTrue({"specforge-discovery","specforge-stack-advisor","specforge-spec-manager","specforge-cicd-manager"}.issubset(ids))
        self.assertEqual("impeccable", report["external_candidates"][0]["id"])
        self.assertEqual("NEEDS_REVIEW", report["external_candidates"][0]["status"])
        self.assertFalse(report["installation_performed"])
        self.assertFalse(report["authorization_granted"])
        self.assertEqual("DECLARED_NOT_AUTHENTICATED", report["context"]["budget_status"])
        self.assertEqual("UNKNOWN", report["external_candidates"][0]["cost"])

    def test_skill_selection_respects_requested_agent_surface(self):
        request = fixture("fixture-a-saas-ui.json")
        request["agent"] = "chatgpt"
        report = recommend_skills(ROOT, request)
        self.assertEqual([], report["recommendations"])
        self.assertEqual("NEEDS_REVIEW", report["external_candidates"][0]["status"])

    def test_local_offline_fixture_does_not_need_mcp(self):
        report = evaluate_mcp(fixture("fixture-b-local-automation.json"))
        self.assertEqual("NOT_NEEDED", report["status"])
        self.assertEqual([], report["candidates"])
        self.assertFalse(report["active"])
        skills = recommend_skills(ROOT, fixture("fixture-b-local-automation-skills.json"))
        self.assertEqual("NOT_NEEDED", skills["status"])
        self.assertEqual([], skills["recommendations"])
        self.assertEqual([], skills["external_candidates"])

    def test_external_documentation_mcp_candidate_stays_inactive_and_unknown_cost(self):
        report = evaluate_mcp(fixture("fixture-c-api-integration.json"))
        self.assertEqual([], validate(packaged_schema("mcp-evaluation-result.schema.json"), report))
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertTrue(any(item["id"] == "context7" for item in report["candidates"]))
        self.assertFalse(report["active"])
        self.assertFalse(report["execution_authorized"])
        self.assertIn("sensitive or high-risk activity requires separate scope review", report["review_reasons"])
        self.assertEqual("DECLARED_NOT_AUTHENTICATED", report["context"]["budget_status"])

    def test_mcp_rejects_unknown_server_and_non_finite_budget(self):
        unknown = {"schema_version":"1.0.0","project_id":"fixture","needs":["docs"],"required_effects":["READ"],"server_ids":["unknown-server"]}
        self.assertEqual("INVALID", evaluate_mcp(unknown)["status"])
        non_finite = {"schema_version":"1.0.0","project_id":"fixture","needs":[],"required_effects":[],"budget":{"amount":float("nan"),"currency":"USD","evidence_state":"reported"}}
        self.assertEqual("INVALID", evaluate_mcp(non_finite)["status"])

    def test_mcp_plan_remains_inactive_and_never_writes(self):
        report = mcp_plan(fixture("fixture-c-api-integration.json"))
        self.assertFalse(report["active"])
        self.assertFalse(report["write_performed"])
        self.assertFalse(report["authorization_granted"])
        self.assertFalse(report["execution_authorized"])
        self.assertFalse(report["configuration"]["active"])

    def test_secret_values_are_rejected_and_ordinary_request_is_review_only(self):
        bad = {"schema_version":"1.0.0","project_id":"fixture","needs":["github"],"required_effects":["READ"],"token":"not-a-real-token"}
        self.assertEqual("INVALID", evaluate_mcp(bad)["status"])
        good = {"schema_version":"1.0.0","project_id":"fixture","needs":["github repository read"],"required_effects":["READ"]}
        report = evaluate_mcp(good)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertFalse(report["execution_authorized"])

    def test_adapter_plan_obeys_its_output_contract(self):
        plan = adapter_plan(ROOT, "codex")
        self.assertEqual([], validate(packaged_schema("adapter-projection-plan.schema.json"), plan))

    def test_chatgpt_has_no_local_skill_projection_or_auth_claim(self):
        plan = adapter_plan(ROOT, "chatgpt")
        self.assertEqual("PLANNED", plan["status"])
        self.assertEqual([], plan["files"])
        self.assertFalse(plan["authorization_granted"])
        self.assertIn("no local skill projection", plan["limitation"])

    def test_agent_diagnostic_reports_probe_without_inference_or_global_reads(self):
        report = describe_agent(ROOT, "codex", doctor=False)
        self.assertFalse(report["inference_started"])
        self.assertFalse(report["global_configuration_read"])
        self.assertIn("available", report["host"])

    def test_cli_operations_are_functional_not_help_only(self):
        env = dict(__import__("os").environ)
        env["PYTHONPATH"] = str(ROOT / "src")
        cases = [
            (["skills","validate","--json"], 0, "VALID"),
            (["skills","list","--json"], 0, "VALID"),
            (["skills","recommend","--input",str(FIXTURES / "fixture-a-saas-ui.json"),"--json"], 0, "RECOMMENDED"),
            (["mcp","list","--json"], 0, "VALID"),
            (["mcp","evaluate","--input",str(FIXTURES / "fixture-b-local-automation.json"),"--json"], 0, "NOT_NEEDED"),
            (["mcp","plan","--input",str(FIXTURES / "fixture-c-api-integration.json"),"--json"], 3, "NEEDS_REVIEW"),
            (["adapter","plan","--input",str(FIXTURES / "adapter-request-codex.json"),"--json"], 0, "PLANNED"),
            (["adapter","audit","--input",str(FIXTURES / "adapter-request-codex.json"),"--json"], 0, "MATCH"),
            (["agent","describe","--agent","chatgpt","--json"], 0, "UNKNOWN"),
        ]
        for args, expected_code, expected_status in cases:
            result = subprocess.run([sys.executable,"-m","specforge",*args],cwd=ROOT,env=env,text=True,capture_output=True,timeout=20)
            self.assertEqual(expected_code,result.returncode,result.stderr+result.stdout)
            self.assertEqual(expected_status,json.loads(result.stdout)["status"])

    def test_doctor_reports_context_separately_from_documented_agent_support(self):
        report = describe_agent(ROOT, "codex", doctor=True)
        self.assertEqual("VERIFIED", report["agent_status"])
        self.assertIn(report["status"], {"READY", "NEEDS_REVIEW", "BLOCKED"})
        self.assertIn("restore", report["project"])
        self.assertFalse(report["inference_started"])
        self.assertFalse(report["global_configuration_read"])

    def test_projection_audit_after_explicit_materialization_is_a_pure_read(self):
        target = self.root / ".claude/skills/specforge-restore/SKILL.md"
        target.parent.mkdir(parents=True)
        shutil.copyfile(ROOT / "skills/core/specforge-restore/SKILL.md", target)
        before = target.read_bytes()
        report = adapter_audit(self.root, "claude-code")
        self.assertEqual("NEEDS_REVIEW", report["status"])  # remaining skills are not materialized
        self.assertEqual(before, target.read_bytes())
        self.assertFalse(report["write_performed"])

    def test_synthetic_handoff_remains_provider_neutral(self):
        profile = fixture("fixture-e-handoff-profile.json")
        synthetic = init_repo(self.root / "handoff-repo")
        (synthetic / "work.txt").write_text("synthetic partial work\n", encoding="utf-8")
        git(synthetic, "add", "work.txt")
        git(synthetic, "commit", "-m", "test: add synthetic partial work")
        checkpoint, _ = save_checkpoint(synthetic)
        handoff, _ = create_handoff(handoff_seed(checkpoint["checkpoint_id"]), synthetic)
        serialized = json.dumps(handoff).casefold()
        self.assertFalse(any(agent in serialized for agent in profile["agents"]))
        self.assertEqual([], handoff["allowed_operations"])
        self.assertIn("does not prove empirical", " ".join(profile["assertions"]))

    def test_mcp_catalog_is_inactive_and_uses_unique_server_ids(self):
        report = list_mcp()
        self.assertEqual("VALID", report["status"], report["issues"])
        self.assertFalse(report["default_active"])
        ids = [entry["id"] for entry in report["servers"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_malformed_registry_returns_structured_invalid_report(self):
        with patch.object(interop, "_catalog", return_value=[]):
            report = validate_skills(ROOT)
        self.assertEqual("INVALID", report["status"])
        self.assertTrue(report["issues"])


if __name__ == "__main__":
    unittest.main()
