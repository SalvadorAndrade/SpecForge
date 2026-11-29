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

    def _skill_graph(self):
        registry = json.loads(json.dumps(interop._catalog("skills-registry.v1.json")))
        skills = registry["skills"][:4]
        ids = [skill["id"] for skill in skills]
        for skill in skills:
            skill["tags"] = []
            skill["compatibility"] = ["codex-cli"]
            skill["dependencies"] = []
        skills[0]["tags"] = ["dependency-test"]
        skills[3]["tags"] = ["dependency-test"]
        skills[0]["dependencies"] = [ids[1]]
        skills[1]["dependencies"] = [ids[2]]
        skills[3]["dependencies"] = [ids[2]]
        registry["skills"] = skills
        registry["candidates"] = []
        request = fixture("fixture-a-saas-ui.json")
        request["needs"] = ["dependency-test"]
        request["agent"] = "codex"
        return registry, request, ids

    def _recommend_with_registry(self, registry, request):
        with patch.object(interop, "validate_skills", return_value={"status": "VALID", "issues": []}), patch.object(interop, "_catalog", return_value=registry):
            return recommend_skills(ROOT, request)

    def test_skill_recommendation_resolves_direct_transitive_and_shared_dependencies(self):
        registry, request, ids = self._skill_graph()
        report = self._recommend_with_registry(registry, request)
        self.assertEqual("RECOMMENDED", report["status"])
        actual = [item["id"] for item in report["recommendations"]]
        self.assertEqual(len(actual), len(set(actual)))
        positions = {skill_id: actual.index(skill_id) for skill_id in ids}
        self.assertLess(positions[ids[2]], positions[ids[1]])
        self.assertLess(positions[ids[1]], positions[ids[0]])
        self.assertLess(positions[ids[2]], positions[ids[3]])
        reasons = {item["id"]: item["selection_reason"] for item in report["recommendations"]}
        self.assertEqual("DIRECT_NEED", reasons[ids[0]])
        self.assertEqual("DIRECT_NEED", reasons[ids[3]])
        self.assertEqual("TRANSITIVE_DEPENDENCY", reasons[ids[2]])
        self.assertEqual([], validate(packaged_schema("skill-selection-result.schema.json"), report))

    def test_incompatible_transitive_skill_blocks_affected_direct_recommendations(self):
        registry, request, ids = self._skill_graph()
        registry["skills"][2]["compatibility"] = ["claude-code-project-skills"]
        report = self._recommend_with_registry(registry, request)
        self.assertEqual("BLOCKED", report["status"])
        self.assertEqual([], report["recommendations"])
        blocked = {item["id"]: item for item in report["blocked_recommendations"]}
        self.assertEqual({ids[0], ids[3]}, set(blocked))
        self.assertIn(ids[1], blocked[ids[0]]["blocking_dependency_ids"])
        self.assertIn(ids[2], blocked[ids[3]]["incompatible_dependencies"])
        self.assertEqual([], validate(packaged_schema("skill-selection-result.schema.json"), report))

    def test_missing_skill_dependency_blocks_selection(self):
        registry, request, _ = self._skill_graph()
        registry["skills"][1]["dependencies"] = ["missing-required-skill"]
        with patch.object(interop, "_catalog", return_value=registry):
            report = recommend_skills(ROOT, request)
        self.assertEqual("BLOCKED", report["status"])
        self.assertTrue(any("missing skill dependency" in issue for issue in report["issues"]))
        self.assertEqual([], report["recommendations"])

    def test_cyclic_skill_dependency_blocks_selection(self):
        registry, request, ids = self._skill_graph()
        registry["skills"][1]["dependencies"] = [ids[0]]
        with patch.object(interop, "_catalog", return_value=registry):
            report = recommend_skills(ROOT, request)
        self.assertEqual("BLOCKED", report["status"])
        self.assertTrue(any("cyclic skill dependency" in issue for issue in report["issues"]))
        self.assertEqual([], report["recommendations"])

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

    def test_mcp_plan_excludes_candidate_missing_required_effects(self):
        request = fixture("fixture-c-api-integration.json")
        request["required_effects"] = ["EXTERNAL_WRITE"]
        report = mcp_plan(request)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertIn("context7", report["candidate_resolution"]["identified_candidate_ids"])
        self.assertEqual([], report["configuration"]["server_ids"])
        self.assertEqual("context7", report["candidate_resolution"]["incompatible_candidates"][0]["id"])
        self.assertFalse(report["configuration"]["active"])
        self.assertFalse(report["execution_authorized"])
        self.assertEqual([], validate(packaged_schema("mcp-evaluation-result.schema.json"), report))

    def test_mcp_plan_marks_additional_effects_for_least_privilege_review(self):
        request = fixture("fixture-c-api-integration.json")
        request["required_effects"] = ["READ"]
        report = mcp_plan(request)
        self.assertEqual(["context7"], report["configuration"]["server_ids"])
        scope = report["configuration"]["server_scope"][0]
        self.assertEqual(["COSTED"], scope["additional_declared_effects"])
        self.assertEqual("REQUIRED", scope["additional_effects_review"])

    def test_mcp_plan_without_compatible_candidate_preserves_rejection_reason(self):
        request = fixture("fixture-c-api-integration.json")
        request["required_effects"] = ["EXTERNAL_WRITE"]
        request["server_ids"] = ["context7"]
        report = mcp_plan(request)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertEqual([], report["candidate_resolution"]["compatible_proposal_ids"])
        self.assertEqual([], report["configuration"]["server_ids"])
        self.assertEqual("REQUIRED_EFFECT_NOT_DOCUMENTED", report["candidates"][0]["scope_compatibility"])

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

    def test_chatgpt_projection_audit_is_not_applicable_not_an_empty_match(self):
        report = adapter_audit(ROOT, "chatgpt")
        self.assertEqual("NOT_APPLICABLE", report["status"])
        self.assertEqual("NOT_APPLICABLE", report["applicability"])
        self.assertEqual([], report["files"])
        self.assertEqual([], validate(packaged_schema("adapter-audit-result.schema.json"), report))

    def test_adapter_audit_distinguishes_missing_conflicting_and_valid_projections(self):
        missing = adapter_audit(self.root, "codex")
        self.assertEqual("NEEDS_REVIEW", missing["status"])
        self.assertEqual(14, missing["missing_count"])
        self.assertEqual([], validate(packaged_schema("adapter-audit-result.schema.json"), missing))

        conflict_target = self.root / ".agents/skills/specforge-restore/SKILL.md"
        conflict_target.parent.mkdir(parents=True)
        conflict_target.write_text("custom local content\n", encoding="utf-8")
        conflict = adapter_audit(self.root, "codex")
        self.assertEqual("CONFLICT", conflict["status"])
        self.assertGreater(conflict["conflict_count"], 0)

        shutil.rmtree(self.root / ".agents", ignore_errors=True)
        registry = interop._catalog("skills-registry.v1.json")
        for item in registry["skills"]:
            target = self.root / ".agents/skills" / item["name"] / "SKILL.md"
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / item["path"], target)
        valid = adapter_audit(self.root, "codex")
        self.assertEqual("MATCH", valid["status"])
        self.assertEqual([], validate(packaged_schema("adapter-audit-result.schema.json"), valid))

    def test_invalid_adapter_audit_is_structured(self):
        with patch.object(interop, "_catalog", return_value=[]):
            report = adapter_audit(self.root, "codex")
        self.assertEqual("INVALID", report["status"])
        self.assertEqual([], validate(packaged_schema("adapter-audit-result.schema.json"), report))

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
        chatgpt_request = self.root / "adapter-request-chatgpt.json"
        chatgpt_request.write_text(json.dumps({"schema_version": "1.0.0", "agent": "chatgpt"}), encoding="utf-8")
        result = subprocess.run([sys.executable, "-m", "specforge", "adapter", "audit", "--input", str(chatgpt_request), "--json"], cwd=ROOT, env=env, text=True, capture_output=True, timeout=20)
        self.assertEqual(0, result.returncode, result.stderr + result.stdout)
        self.assertEqual("NOT_APPLICABLE", json.loads(result.stdout)["status"])
        result = subprocess.run([sys.executable, "-m", "specforge", "agent", "doctor", "--agent", "chatgpt", "--json"], cwd=ROOT, env=env, text=True, capture_output=True, timeout=20)
        self.assertEqual(3, result.returncode, result.stderr + result.stdout)
        doctor = json.loads(result.stdout)
        self.assertEqual("NEEDS_REVIEW", doctor["status"])
        self.assertEqual("UNKNOWN", doctor["effective_permissions"])

    def test_doctor_reports_context_separately_from_documented_agent_support(self):
        report = describe_agent(ROOT, "codex", doctor=True)
        self.assertEqual("VERIFIED", report["agent_status"])
        self.assertIn(report["status"], {"READY", "NEEDS_REVIEW", "BLOCKED", "STALE"})
        self.assertIn("context_readiness", report)
        self.assertFalse(report["inference_started"])
        self.assertFalse(report["global_configuration_read"])

    def _doctor_with(self, *, host=None, adapter="AVAILABLE", restore_status="READY", audit_status="READY", projection_status="MATCH"):
        (self.root / "AGENTS.md").write_text("# Local fixture instructions\n", encoding="utf-8")
        (self.root / "CLAUDE.md").write_text("See AGENTS.md\n", encoding="utf-8")
        host = host or {"executable": "codex", "available": True, "version": "codex test", "probe": "version only"}
        projection = {"status": projection_status, "missing_count": 0 if projection_status == "MATCH" else 14, "conflict_count": 1 if projection_status == "CONFLICT" else 0}
        with patch.object(interop, "_host_version", return_value=host), patch.object(interop, "_adapter_availability", return_value=adapter), patch.object(interop, "restore_context", return_value={"status": restore_status}), patch.object(interop, "audit_context", return_value={"status": audit_status}), patch.object(interop, "adapter_audit", return_value=projection):
            return describe_agent(self.root, "codex", doctor=True)

    def test_agent_doctor_requires_executable_and_observed_version_for_ready(self):
        missing = self._doctor_with(host={"executable": "codex", "available": False, "version": None, "probe": "command not found"})
        self.assertEqual("BLOCKED", missing["status"])
        unknown = self._doctor_with(host={"executable": "codex", "available": True, "version": None, "probe": "version probe failed"})
        self.assertEqual("NEEDS_REVIEW", unknown["status"])
        self.assertEqual("UNKNOWN", unknown["executable"]["version"])

    def test_agent_doctor_context_ready_cannot_hide_absent_adapter_or_bad_projection(self):
        absent_adapter = self._doctor_with(adapter="UNAVAILABLE")
        self.assertEqual("BLOCKED", absent_adapter["status"])
        incomplete_projection = self._doctor_with(projection_status="NEEDS_REVIEW")
        self.assertEqual("NEEDS_REVIEW", incomplete_projection["status"])
        conflicting_projection = self._doctor_with(projection_status="CONFLICT")
        self.assertEqual("NEEDS_REVIEW", conflicting_projection["status"])

    def test_agent_doctor_preserves_blocked_context(self):
        report = self._doctor_with(restore_status="BLOCKED", audit_status="BLOCKED")
        self.assertEqual("BLOCKED", report["status"])
        self.assertEqual("BLOCKED", report["context_readiness"]["status"])

    def test_local_agent_doctor_ready_does_not_infer_external_permissions(self):
        report = self._doctor_with()
        self.assertEqual("READY", report["status"])
        self.assertEqual("AVAILABLE", report["adapter_availability"])
        self.assertTrue(report["documented_capabilities"])
        self.assertEqual("UNKNOWN", report["authorization"])
        self.assertEqual("UNKNOWN", report["effective_permissions"])
        self.assertEqual([], validate(packaged_schema("agent-doctor-result.schema.json"), report))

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
