from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from specforge.approvals import validate_approval
from specforge.contracts import check_schema, packaged_schema, read_json, validate
from specforge.discovery import analyze_discovery
from specforge.git.inspector import GitInspector
from specforge.manifest import _load_manifest_schema, validate_manifest
from specforge.readiness import evaluate_readiness
from specforge.references import validate_references
from tests.helpers import commit_all, init_repo, save_checkpoint


ROOT = Path(__file__).resolve().parents[1]


def fixture(path: str):
    return read_json(ROOT / path)


class DiscoveryReadinessTests(unittest.TestCase):
    def run_cli(self, *args: str):
        return subprocess.run([sys.executable, "-m", "specforge", *args], cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20, check=False)

    def test_all_new_and_canonical_schemas_pass_meta_schema(self):
        for name in ("discovery-brief.schema.json", "approval-evidence.schema.json", "readiness-profile.schema.json", "acceptance-catalog.schema.json", "context-checkpoint.schema.json", "context-handoff-v1.1.schema.json"):
            with self.subTest(name=name):
                check_schema(packaged_schema(name))
        check_schema(read_json(ROOT / "schemas/project-manifest.schema.json"))

    def test_manifest_schema_falls_back_to_installed_wheel_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            target_project = base / "target-project"
            target_project.mkdir()
            installed = base / "share/specforge/schemas/project-manifest.schema.json"
            installed.parent.mkdir(parents=True)
            shutil.copy2(ROOT / "schemas/project-manifest.schema.json", installed)
            fake_module = base / "lib/python/site-packages/specforge/manifest.py"
            with patch("specforge.manifest.__file__", str(fake_module)), patch("specforge.manifest.get_path", return_value=str(base)):
                schema, source = _load_manifest_schema(target_project)
        self.assertEqual("installed-package", source)
        self.assertEqual("1.0.0", schema["$id"].split(":")[-1])

    def test_evaluated_project_cannot_override_canonical_manifest_schema(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = init_repo(Path(temporary) / "other-project")
            (target / "schemas").mkdir()
            (target / "schemas/project-manifest.schema.json").write_text('{"type":"object"}', encoding="utf-8")
            invalid = fixture("examples/manifests/project.valid.json")
            invalid["project"].pop("name")
            report = validate_manifest(target, invalid)
        self.assertEqual("INVALID", report["status"])
        self.assertEqual("canonical-source-tree", report["schema_source"])
        self.assertTrue(report["schema_sha256"])

    def test_discovery_complete_and_incomplete_briefs_are_distinguished(self):
        complete = analyze_discovery(fixture("examples/discovery/brief.sufficient.json"))
        incomplete = analyze_discovery(fixture("examples/discovery/brief.incomplete.json"))
        invalid = analyze_discovery(fixture("examples/discovery/brief.invalid-unknown-field.json"))
        self.assertEqual("COMPLETE", complete["status"])
        self.assertFalse(complete["readiness_granted"])
        self.assertEqual("NEEDS_INPUT", incomplete["status"])
        self.assertEqual("INVALID", invalid["status"])
        self.assertIn("project.problem", incomplete["missing"])
        self.assertTrue(any(item["blocking"] for item in incomplete["questions"]))

    def test_explicit_decision_conflict_is_detected(self):
        result = analyze_discovery(fixture("examples/discovery/brief.contradictory.json"))
        self.assertEqual("NEEDS_INPUT", result["status"])
        self.assertTrue(any("manifest.stack" in item["description"] for item in result["contradictions"]))

    def test_discovery_not_applicable_decision_needs_evidence_reference(self):
        brief = fixture("examples/discovery/brief.sufficient.json")
        brief["scope"].pop("mvp")
        # A non-applicability record without an evidence reference cannot clear a required field.
        brief["decision_register"][0].pop("evidence_reference")
        result = analyze_discovery(brief, ["scope.mvp"])
        self.assertEqual("NEEDS_INPUT", result["status"])

    def test_implementation_minimum_fields_cannot_be_waived_by_not_applicable_reference(self):
        profile = fixture("examples/readiness/profile.automation-implementation.json")
        brief = fixture("examples/discovery/brief.sufficient.json")
        for field in ("requirements.functional", "constraints", "success_criteria"):
            section, key = field.split(".") if "." in field else ("", field)
            if section:
                brief[section].pop(key)
            else:
                brief.pop(key)
            brief["decision_register"].append({
                "id": "na-" + field.replace(".", "-"),
                "subject_ref": "discovery." + field,
                "status": "not_applicable",
                "evidence_reference": "docs/operations/checkpoint.md",
                "rationale": "Negative test: existing evidence reference is not authority to waive an activity minimum.",
            })
        result = evaluate_readiness(ROOT, "G0", profile=profile, discovery=brief)
        self.assertEqual("BLOCKED", result["status"])
        self.assertTrue({"requirements.functional", "constraints", "success_criteria"}.issubset(set(result["discovery"]["missing"])))
        self.assertEqual(3, len([item for item in result["discovery"]["exceptions_requiring_review"] if item["classification"] == "non_waivable"]))
        self.assertTrue(all(item["status"] == "FAIL" for item in result["checks"] if item["id"].startswith("G0-NOT-APPLICABLE-")))
        with tempfile.TemporaryDirectory() as temporary:
            brief_path = Path(temporary) / "brief.json"
            brief_path.write_text(json.dumps(brief), encoding="utf-8")
            cli = self.run_cli("discover", "--input", str(brief_path), "--profile", "examples/readiness/profile.automation-implementation.json", "--json")
        self.assertEqual(3, cli.returncode)
        self.assertIn("requirements.functional", json.loads(cli.stdout)["missing"])

        # Removing all criterion IDs from an implementation profile also cannot
        # turn off the activity-level acceptance prerequisite.
        profile["required_acceptance_refs"] = []
        no_criteria = evaluate_readiness(ROOT, "G2", profile=profile, discovery=fixture("examples/discovery/brief.sufficient.json"))
        acceptance = next(item for item in no_criteria["checks"] if item["id"] == "G2-ACCEPTANCE-CRITERIA")
        self.assertEqual("FAIL", acceptance["status"])

    def test_not_applicable_profile_addition_requires_independent_review(self):
        profile = fixture("examples/readiness/profile.automation-local-read.json")
        brief = fixture("examples/discovery/brief.sufficient.json")
        brief["project"].pop("problem")
        brief["decision_register"].append({
            "id": "na-project-problem",
            "subject_ref": "discovery.project.problem",
            "status": "not_applicable",
            "evidence_reference": "docs/operations/checkpoint.md",
            "rationale": "Synthetic conditional exception for regression coverage.",
        })
        result = evaluate_readiness(ROOT, "G0", profile=profile, discovery=brief)
        self.assertEqual("NEEDS_REVIEW", result["status"])
        exception = result["discovery"]["exceptions_requiring_review"][0]
        self.assertEqual("conditional", exception["classification"])
        self.assertEqual("NEEDS_REVIEW", exception["status"])
        self.assertTrue(any(item["id"].startswith("G0-NOT-APPLICABLE-PROJECT-PROBLEM") and item["status"] == "NEEDS_REVIEW" for item in result["checks"]))
        with tempfile.TemporaryDirectory() as temporary:
            brief_path = Path(temporary) / "brief.json"
            brief_path.write_text(json.dumps(brief), encoding="utf-8")
            cli = self.run_cli("discover", "--input", str(brief_path), "--profile", "examples/readiness/profile.automation-local-read.json", "--json")
        self.assertEqual(3, cli.returncode)
        self.assertEqual("NEEDS_REVIEW", json.loads(cli.stdout)["status"])

    def test_manifest_structural_and_semantic_cases(self):
        root = ROOT
        valid = validate_manifest(root, fixture("examples/manifests/project.valid.json"))
        approved = validate_manifest(root, fixture("examples/manifests/project.approved-components.json"), as_of="2026-11-26T00:00:00Z")
        duplicate = validate_manifest(root, fixture("examples/manifests/project.semantic-duplicate-skill-ids.json"))
        budget = fixture("examples/manifests/project.valid.json")
        budget["budgets"]["ai"]["additional_monthly_usd"] = 1
        empty = fixture("examples/manifests/project.valid.json")
        empty["project"]["name"] = "   "
        derived = fixture("examples/manifests/project.valid.json")
        derived["readiness"] = {"status": "ready"}
        accepted_risk = fixture("examples/manifests/project.approved-components.json")
        accepted_risk["starter"]["security_review"]["status"] = "accepted-risk"
        accepted_risk["starter"]["security_review"].pop("approval_reference", None)
        self.assertEqual("VALID", valid["status"])
        self.assertEqual("VALID", approved["status"])
        self.assertEqual("not_verified", approved["approval_authenticity"])
        self.assertEqual("INVALID", duplicate["status"])
        self.assertTrue(any("duplicate identifier" in error for error in duplicate["semantic_errors"]))
        self.assertEqual("INVALID", validate_manifest(root, budget)["status"])
        self.assertEqual("INVALID", validate_manifest(root, empty)["status"])
        self.assertEqual("INVALID", validate_manifest(root, derived)["status"])
        self.assertEqual("INVALID", validate_manifest(root, accepted_risk)["status"])

    def test_starter_none_is_explicit_and_distinct_from_undecided(self):
        undecided = fixture("examples/manifests/project.valid.json")
        undecided["starter"] = {"status": "undecided"}
        self.assertEqual("VALID", validate_manifest(ROOT, undecided)["status"])

        incomplete_none = fixture("examples/manifests/project.valid.json")
        incomplete_none["starter"] = {"status": "none", "approval_reference": "examples/manifests/approvals/starter-none.json"}
        self.assertEqual("INVALID", validate_manifest(ROOT, incomplete_none)["status"])
        undecided_with_component = fixture("examples/manifests/project.valid.json")
        undecided_with_component["starter"] = {"status": "undecided", "id": "external-choice"}
        self.assertEqual("INVALID", validate_manifest(ROOT, undecided_with_component)["status"])
        wrong_action = fixture("examples/manifests/project.no-starter.json")
        wrong_action["starter"]["approval_reference"] = "examples/manifests/approvals/starter.json"
        self.assertEqual("INVALID", validate_manifest(ROOT, wrong_action)["status"])

        invalid_none_decision = fixture("examples/discovery/brief.sufficient.json")
        invalid_none_decision["decision_register"].append({"id": "starter-none-invalid", "subject_ref": "manifest.starter", "status": "none", "evidence_reference": "docs/operations/checkpoint.md"})
        self.assertEqual("INVALID", analyze_discovery(invalid_none_decision)["status"])

        explicit_none = validate_manifest(ROOT, fixture("examples/manifests/project.no-starter.json"), as_of="2026-11-26T00:00:00Z")
        self.assertEqual("VALID", explicit_none["status"])
        self.assertFalse(explicit_none["readiness_granted"])
        self.assertEqual("not_verified", explicit_none["effective_permissions"])

        profile = fixture("examples/readiness/profile.automation-implementation.json")
        profile.update(activity="initialize", profile_id="automation-initialize-no-starter-v1")
        manifest = fixture("examples/manifests/project.no-starter.json")
        manifest["readiness_profile"] = profile["profile_id"]
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["decision_register"] = [
            {"id": "deployment-choice", "subject_ref": "manifest.deployment", "status": "approved", "evidence_reference": "examples/manifests/approvals/deployment.json", "rationale": "Approved local target for this fixture."},
            {"id": "starter-choice", "subject_ref": "manifest.starter", "status": "none", "evidence_reference": "examples/manifests/approvals/starter-none.json", "rationale": manifest["starter"]["none_reason"]},
        ]
        report = evaluate_readiness(ROOT, "G1", profile=profile, discovery=discovery, manifest=manifest, as_of="2026-11-26T00:00:00Z")
        checks = {item["id"]: item for item in report["checks"]}
        self.assertEqual("PASS", checks["G1-STARTER"]["status"])
        self.assertIn("does not waive feature/security requirements", checks["G1-STARTER"]["reason"])
        self.assertEqual("NEEDS_REVIEW", checks["G1-APPROVAL-DECLARATIONS"]["status"])
        self.assertFalse(report["authorization_granted"])

    def test_all_named_invalid_manifest_fixtures_are_rejected(self):
        for path in sorted((ROOT / "examples/manifests").glob("project.invalid*.json")):
            with self.subTest(path=path.name):
                self.assertEqual("INVALID", validate_manifest(ROOT, read_json(path))["status"])

    def test_discovery_positive_budget_requires_matching_declared_approval(self):
        profile = fixture("examples/readiness/profile.automation-local-read.json")
        brief = fixture("examples/discovery/brief.sufficient.json")
        brief["budget"] = {"additional_usd": 10, "approval_reference": "examples/manifests/approvals/discovery-budget.json"}
        result = evaluate_readiness(ROOT, "G0", profile=profile, discovery=brief, as_of="2026-11-26T00:00:00Z")
        budget_check = next(item for item in result["checks"] if item["id"] == "G0-ADDITIONAL-BUDGET-APPROVAL")
        self.assertEqual("NEEDS_REVIEW", result["status"])
        self.assertEqual("NEEDS_REVIEW", budget_check["status"])

    def test_manifest_uri_format_is_asserted_explicitly(self):
        manifest = fixture("examples/manifests/project.valid.json")
        manifest["skills"][0]["source"] = "https://example.org/bad path"
        report = validate_manifest(ROOT, manifest)
        self.assertEqual("INVALID", report["status"])
        self.assertTrue(any("uri" in error.lower() for error in report["errors"]))
        unsupported = {"type": "string", "format": "future-format"}
        with self.assertRaises(Exception):
            validate(unsupported, "anything")

    def test_approval_expiry_revocation_and_scope_are_fail_closed(self):
        common = {"expected_action": "manifest.stack.approve", "project_id": "sample-automation", "required_role": "product_owner", "required_scope": ("selection:stack",), "as_of": "2026-11-26T00:00:00Z"}
        expired = validate_approval(ROOT, "examples/manifests/approvals/expired.json", **common)
        revoked = validate_approval(ROOT, "examples/manifests/approvals/revoked.json", **common)
        scope = validate_approval(ROOT, "examples/manifests/approvals/out-of-scope.json", **common)
        self.assertEqual("BLOCKED", expired["status"])
        self.assertEqual("BLOCKED", revoked["status"])
        self.assertEqual("BLOCKED", scope["status"])

    def test_readiness_local_read_can_be_ready_without_deployment(self):
        profile = fixture("examples/readiness/profile.automation-local-read.json")
        discovery = fixture("examples/discovery/brief.sufficient.json")
        manifest = fixture("examples/manifests/project.valid.json")
        manifest["readiness_profile"] = profile["profile_id"]
        g0 = evaluate_readiness(ROOT, "G0", profile=profile, discovery=discovery)
        g1 = evaluate_readiness(ROOT, "G1", profile=profile, discovery=discovery, manifest=manifest)
        g2 = evaluate_readiness(ROOT, "G2", profile=profile, discovery=discovery, manifest=manifest)
        self.assertEqual("READY", g0["status"])
        self.assertEqual("READY", g1["status"])
        self.assertEqual("READY", g2["status"])
        self.assertFalse(g2["authorization_granted"])
        deployment = next(item for item in g1["checks"] if item["id"] == "G1-DEPLOYMENT")
        self.assertEqual("NOT_APPLICABLE", deployment["status"])

    def test_profile_cannot_disable_activity_minimums_or_force_nonapplicable_deployment(self):
        profile = fixture("examples/readiness/profile.automation-implementation.json")
        profile["require_context"] = False
        profile["require_evidence"] = False
        profile["require_stack"] = False
        profile["required_acceptance_refs"] = ["CA-003-01"]
        manifest = fixture("examples/manifests/project.valid.json")
        discovery = fixture("examples/discovery/brief.sufficient.json")
        report = evaluate_readiness(ROOT, "G2", profile=profile, discovery=discovery, manifest=manifest)
        self.assertTrue(report["effective_controls"]["require_context"])
        self.assertTrue(report["effective_controls"]["require_evidence"])
        self.assertTrue(report["effective_controls"]["require_stack"])
        checks = {item["id"]: item for item in report["checks"]}
        self.assertEqual("FAIL", checks["G2-REFERENCED-EVIDENCE"]["status"])
        self.assertEqual("FAIL", checks["G2-TECHNICAL-DECISIONS"]["status"])

        local_profile = fixture("examples/readiness/profile.automation-local-read.json")
        local_profile["require_deployment"] = True
        local_profile["require_starter"] = True
        local_manifest = fixture("examples/manifests/project.valid.json")
        local_manifest["readiness_profile"] = local_profile["profile_id"]
        local = evaluate_readiness(ROOT, "G1", profile=local_profile, discovery=discovery, manifest=local_manifest)
        local_checks = {item["id"]: item for item in local["checks"]}
        self.assertEqual("NOT_APPLICABLE", local_checks["G1-DEPLOYMENT"]["status"])
        self.assertEqual("NOT_APPLICABLE", local_checks["G1-STARTER"]["status"])

    def test_readiness_rejects_conflicting_manifest_decision(self):
        profile = fixture("examples/readiness/profile.automation-local-read.json")
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["decision_register"][0]["status"] = "approved"
        discovery["decision_register"][0]["evidence_reference"] = "examples/manifests/approvals/deployment.json"
        manifest = fixture("examples/manifests/project.valid.json")
        result = evaluate_readiness(ROOT, "G1", profile=profile, discovery=discovery, manifest=manifest)
        self.assertEqual("BLOCKED", result["status"])
        check = next(item for item in result["checks"] if item["id"] == "G1-DECISION-DEPLOYMENT")
        self.assertEqual("FAIL", check["status"])

    def test_readiness_profiles_consider_type_maturity_risk_and_activity(self):
        profile = fixture("examples/readiness/profile.web-high-risk-deploy.json")
        discovery = fixture("examples/discovery/brief.sufficient.json")
        result = evaluate_readiness(ROOT, "G0", profile=profile, discovery=discovery)
        self.assertEqual("BLOCKED", result["status"])
        failed = {item["id"] for item in result["checks"] if item["status"] == "FAIL"}
        self.assertIn("G0-PROFILE-PROJECT_TYPE", failed)
        self.assertIn("G0-PROFILE-MATURITY", failed)
        self.assertIn("G0-PROFILE-RISK_CLASSIFICATION", failed)

    def test_manifest_approval_declarations_require_independent_review_for_g1(self):
        profile = fixture("examples/readiness/profile.automation-implementation.json")
        manifest = fixture("examples/manifests/project.approved-components.json")
        manifest["readiness_profile"] = profile["profile_id"]
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["decision_register"][0]["status"] = "approved"
        discovery["decision_register"][0]["evidence_reference"] = "examples/manifests/approvals/deployment.json"
        result = evaluate_readiness(ROOT, "G1", profile=profile, discovery=discovery, manifest=manifest, as_of="2026-11-26T00:00:00Z")
        self.assertEqual("NEEDS_REVIEW", result["status"])
        self.assertTrue(any("authenticity is unverified" in item["reason"] for item in result["checks"]))

    def test_g2_unverified_scope_declaration_never_grants_permission(self):
        profile = fixture("examples/readiness/profile.automation-implementation.json")
        manifest = fixture("examples/manifests/project.approved-components.json")
        manifest["readiness_profile"] = profile["profile_id"]
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["decision_register"][0]["status"] = "approved"
        discovery["decision_register"][0]["evidence_reference"] = "examples/manifests/approvals/deployment.json"
        result = evaluate_readiness(ROOT, "G2", profile=profile, discovery=discovery, manifest=manifest, as_of="2026-11-26T00:00:00Z")
        auth_check = next(item for item in result["checks"] if item["id"] == "G2-SCOPE-AUTHORIZATION")
        self.assertEqual("NEEDS_REVIEW", auth_check["status"])
        self.assertFalse(result["authorization_granted"])
        self.assertEqual("not_checked", result["effective_permissions"])

    def test_g2_reuses_context_engine_restore(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = init_repo(Path(temporary) / "repo")
            (root / "schemas").mkdir()
            shutil.copy2(ROOT / "schemas/project-manifest.schema.json", root / "schemas/project-manifest.schema.json")
            for relative in ("docs/product/vision.md", "docs/architecture/overview.md", "docs/architecture/project-manifest.md", "docs/specifications/acceptance.md"):
                destination = root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / relative, destination)
            manifest = fixture("examples/manifests/project.valid.json")
            profile = fixture("examples/readiness/profile.automation-local-read.json")
            profile["require_context"] = True
            manifest["readiness_profile"] = profile["profile_id"]
            sample_path = root / "examples/manifests/project.valid.json"
            sample_path.parent.mkdir(parents=True)
            sample_path.write_text(json.dumps(manifest), encoding="utf-8")
            (root / "docs/product/vision.md").parent.mkdir(parents=True, exist_ok=True)
            commit_all(root, "test: prepare readiness project")
            save_checkpoint(root)
            commit_all(root, "test: persist readiness context")
            discovery = fixture("examples/discovery/brief.sufficient.json")
            result = evaluate_readiness(root, "G2", profile=profile, discovery=discovery, manifest=manifest)
            context_check = next(item for item in result["checks"] if item["id"] == "G2-CURRENT-CONTEXT")
            self.assertEqual("PASS", context_check["status"])
            self.assertEqual("READY", result["status"])
            context_observation = result["evaluation_identity"]["evidence_observations"]["context"]
            self.assertEqual("READY", context_observation["status"])
            self.assertTrue(context_observation["checkpoint_id"])
            self.assertTrue(context_observation["references"])
            self.assertTrue(all(item["validation_status"] == "MATCH" and item["observed_sha256"] for item in context_observation["references"]))

    def test_evidence_observation_changes_effective_identity_without_declared_input_changes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = init_repo(Path(temporary) / "independent-observation")
            for relative in ("docs/product/vision.md", "docs/architecture/overview.md", "docs/architecture/project-manifest.md", "docs/specifications/acceptance.md"):
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("Independent synthetic project documentation.\n", encoding="utf-8")
            evidence_path = root / "evidence/observed.md"
            evidence_path.parent.mkdir(parents=True)
            evidence_path.write_text("First observed evidence.\n", encoding="utf-8")
            commit_all(root, "test: prepare evidence observation repository")

            profile = fixture("examples/readiness/profile.automation-local-read.json")
            profile["profile_id"] = "independent-observation-profile"
            discovery = fixture("examples/discovery/brief.sufficient.json")
            manifest = fixture("examples/manifests/project.valid.json")
            manifest["readiness_profile"] = profile["profile_id"]
            declared = {"path": "evidence/observed.md", "purpose": "synthetic evidence", "sha256": hashlib.sha256(evidence_path.read_bytes()).hexdigest()}
            first = evaluate_readiness(root, "G2", profile=profile, discovery=discovery, manifest=manifest, evidence=[declared], as_of="2026-11-26T00:00:00Z")
            self.assertEqual("READY", first["status"])

            evidence_path.write_text("Changed observed evidence.\n", encoding="utf-8")
            second = evaluate_readiness(root, "G2", profile=profile, discovery=discovery, manifest=manifest, evidence=[declared], as_of="2026-11-26T00:00:00Z")
            first_identity = first["evaluation_identity"]
            second_identity = second["evaluation_identity"]
            first_observed = first_identity["evidence_observations"]["declared_references"]["references"][0]
            second_observed = second_identity["evidence_observations"]["declared_references"]["references"][0]
            self.assertEqual(first_identity["declared_input_fingerprint"], second_identity["declared_input_fingerprint"])
            self.assertNotEqual(first_observed["observed_sha256"], second_observed["observed_sha256"])
            self.assertNotEqual(first_identity["effective_evaluation_id"], second_identity["effective_evaluation_id"])
            self.assertNotEqual("READY", second["status"])
            self.assertIn(second_observed["validation_status"], {"NEEDS_REVIEW", "STALE", "BLOCKED"})

    def test_acceptance_catalog_resolves_exact_ids_in_an_independent_project(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = init_repo(Path(temporary) / "independent")
            for relative in ("docs/product/vision.md", "docs/architecture/overview.md", "docs/architecture/project-manifest.md", "docs/specifications/acceptance.md"):
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("Independent synthetic project documentation.\n", encoding="utf-8")
            evidence_path = root / "evidence/implementation.md"
            evidence_path.parent.mkdir(parents=True)
            evidence_path.write_text("Synthetic implementation evidence.\n", encoding="utf-8")
            commit_all(root, "test: prepare independent readiness repository")
            identity = GitInspector(root).inspect().repository_identity
            profile = fixture("examples/readiness/profile.automation-implementation.json")
            profile["profile_id"] = "independent-profile"
            profile["required_acceptance_refs"] = ["REQ-INDEPENDENT-01"]
            discovery = fixture("examples/discovery/brief.sufficient.json")
            discovery["project"]["id"] = "independent-project"
            manifest = fixture("examples/manifests/project.valid.json")
            manifest["project"]["id"] = "independent-project"
            manifest["project"]["slug"] = "independent-project"
            manifest["readiness_profile"] = profile["profile_id"]
            digest = hashlib.sha256(evidence_path.read_bytes()).hexdigest()
            catalog = {
                "schema_version": "1.0.0",
                "project": {"id": "independent-project", "repository_identity": identity},
                "criteria": [{
                    "id": "REQ-INDEPENDENT-01",
                    "applicability": "applicable",
                    "statement": "The project records a local acceptance requirement.",
                    "evidence": [{"path": "evidence/implementation.md", "sha256": digest}],
                }],
            }
            catalog_path = root / "specs/acceptance.json"
            catalog_path.parent.mkdir(parents=True)
            catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
            commit_all(root, "test: record project-owned acceptance catalog")
            result = evaluate_readiness(
                root,
                "G2",
                profile=profile,
                discovery=discovery,
                manifest=manifest,
                evidence=[{"path": "evidence/implementation.md", "purpose": "synthetic", "sha256": digest}],
                acceptance_catalog=catalog,
                acceptance_catalog_path="specs/acceptance.json",
                as_of="2026-11-26T00:00:00Z",
            )
            acceptance_check = next(item for item in result["checks"] if item["id"] == "G2-ACCEPTANCE-CRITERIA")
            self.assertEqual("PASS", acceptance_check["status"])
            self.assertEqual("independent-project", result["evaluation_identity"]["project_id"])
            self.assertEqual(identity, result["evaluation_identity"]["repository_identity"])
            observed_acceptance = result["evaluation_identity"]["evidence_observations"]["acceptance_criteria"]
            self.assertEqual("READY", observed_acceptance["status"])
            acceptance_evidence = observed_acceptance["criteria"][0]["evidence"][0]
            self.assertEqual(digest, acceptance_evidence["declared_sha256"])
            self.assertEqual(digest, acceptance_evidence["observed_sha256"])
            self.assertEqual("READY", acceptance_evidence["validation_status"])
            self.assertFalse((root / "docs/planning/sprints/sprint-003.md").exists())

            catalog["criteria"][0]["applicability"] = "not_applicable"
            catalog["criteria"][0]["rationale"] = "This criterion does not apply to the independent synthetic project."
            not_applicable = evaluate_readiness(
                root,
                "G2",
                profile=profile,
                discovery=discovery,
                manifest=manifest,
                evidence=[{"path": "evidence/implementation.md", "purpose": "synthetic", "sha256": digest}],
                acceptance_catalog=catalog,
                acceptance_catalog_path="specs/acceptance.json",
                as_of="2026-11-26T00:00:00Z",
            )
            not_applicable_check = next(item for item in not_applicable["checks"] if item["id"] == "G2-ACCEPTANCE-CRITERIA")
            self.assertEqual("NEEDS_REVIEW", not_applicable_check["status"])
            self.assertEqual("NEEDS_REVIEW", not_applicable["acceptance_catalog"]["criteria"][0]["status"])

    def test_readiness_evaluation_identity_changes_when_relevant_inputs_change(self):
        profile = fixture("examples/readiness/profile.automation-local-read.json")
        discovery = fixture("examples/discovery/brief.sufficient.json")
        first = evaluate_readiness(ROOT, "G0", profile=profile, discovery=discovery, as_of="2026-11-26T00:00:00Z")
        updated = json.loads(json.dumps(discovery))
        updated["assumptions"].append("A relevant assumption was revised.")
        second = evaluate_readiness(ROOT, "G0", profile=profile, discovery=updated, as_of="2026-11-26T00:00:00Z")
        repeated = evaluate_readiness(ROOT, "G0", profile=profile, discovery=discovery, as_of="2026-11-26T00:00:00Z")
        self.assertNotEqual(first["input_fingerprint"], second["input_fingerprint"])
        self.assertNotEqual(first["evaluation_identity"]["input_digests"]["discovery_brief_sha256"], second["evaluation_identity"]["input_digests"]["discovery_brief_sha256"])
        self.assertEqual(first["evaluation_identity"]["input_fingerprint"], repeated["evaluation_identity"]["input_fingerprint"])
        self.assertEqual("specforge-core-readiness-minimums", first["evaluation_identity"]["policy"]["id"])
        self.assertEqual("2026-11-26T00:00:00Z", first["evaluation_identity"]["evaluated_at"])

    def test_malformed_readiness_inputs_return_structured_blockers(self):
        malformed_profile = evaluate_readiness(ROOT, "G0", profile=["not", "an", "object"], discovery=[])
        self.assertEqual("BLOCKED", malformed_profile["status"])
        self.assertIsInstance(malformed_profile.get("errors"), list)
        profile = fixture("examples/readiness/profile.automation-local-read.json")
        malformed_discovery = evaluate_readiness(ROOT, "G0", profile=profile, discovery={"unexpected": True})
        self.assertEqual("BLOCKED", malformed_discovery["status"])
        self.assertIsInstance(malformed_discovery.get("checks"), list)
        malformed_manifest = evaluate_readiness(
            ROOT,
            "G1",
            profile=profile,
            discovery=fixture("examples/discovery/brief.sufficient.json"),
            manifest=["not", "an", "object"],
        )
        self.assertEqual("BLOCKED", malformed_manifest["status"])
        self.assertIsInstance(malformed_manifest.get("checks"), list)
        malformed_evidence = evaluate_readiness(ROOT, "G2", profile=fixture("examples/readiness/profile.automation-local-read.json"), evidence={"path": "bad"})
        self.assertEqual("BLOCKED", malformed_evidence["status"])
        self.assertIn("JSON array", malformed_evidence["errors"][0])

    def test_g3_is_implemented_and_g4_g5_remain_blocked(self):
        g3 = evaluate_readiness(ROOT, "G3", evaluation_bundle=None)
        self.assertEqual("BLOCKED", g3["status"])
        self.assertTrue(g3["implemented"])
        self.assertFalse(g3["close_authorized"])
        for gate in ("G4", "G5"):
            with self.subTest(gate=gate):
                result = evaluate_readiness(ROOT, gate, profile=fixture("examples/readiness/profile.automation-local-read.json"))
                self.assertEqual("BLOCKED", result["status"])
                self.assertFalse(result["implemented"])

    def test_cli_discovery_manifest_and_readiness_commands(self):
        incomplete = self.run_cli("discover", "--input", "examples/discovery/brief.incomplete.json", "--json")
        manifest = self.run_cli("manifest", "validate", "--input", "examples/manifests/project.valid.json", "--json")
        gate = self.run_cli("readiness", "evaluate", "--gate", "G0", "--profile", "examples/readiness/profile.automation-local-read.json", "--discovery", "examples/discovery/brief.sufficient.json", "--json")
        unimplemented = self.run_cli("readiness", "evaluate", "--gate", "G3", "--json")
        self.assertEqual(3, incomplete.returncode)
        self.assertEqual("NEEDS_INPUT", json.loads(incomplete.stdout)["status"])
        self.assertEqual(0, manifest.returncode, manifest.stdout + manifest.stderr)
        self.assertEqual("VALID", json.loads(manifest.stdout)["status"])
        self.assertEqual(0, gate.returncode, gate.stdout + gate.stderr)
        self.assertEqual("READY", json.loads(gate.stdout)["status"])
        self.assertEqual(5, unimplemented.returncode)
        self.assertEqual("BLOCKED", json.loads(unimplemented.stdout)["status"])
        self.assertTrue(json.loads(unimplemented.stdout)["implemented"])

    def test_cli_resolves_confined_acceptance_catalog_in_an_independent_project(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = init_repo(Path(temporary) / "independent")
            for relative in ("docs/product/vision.md", "docs/architecture/overview.md", "docs/architecture/project-manifest.md", "docs/specifications/acceptance.md"):
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("Independent project documentation.\n", encoding="utf-8")
            evidence = root / "evidence/readiness.md"
            evidence.parent.mkdir(parents=True)
            evidence.write_text("Synthetic acceptance evidence.\n", encoding="utf-8")
            profile = fixture("examples/readiness/profile.automation-local-read.json")
            profile["profile_id"] = "independent-cli-profile"
            profile["required_acceptance_refs"] = ["REQ-CLI-01"]
            discovery = fixture("examples/discovery/brief.sufficient.json")
            manifest = fixture("examples/manifests/project.valid.json")
            manifest["readiness_profile"] = profile["profile_id"]
            digest = hashlib.sha256(evidence.read_bytes()).hexdigest()
            catalog = {
                "schema_version": "1.0.0",
                "project": {"id": discovery["project"]["id"], "repository_identity": GitInspector(root).inspect().repository_identity},
                "criteria": [{"id": "REQ-CLI-01", "applicability": "applicable", "statement": "The evidence is linked by the exact criterion ID.", "evidence": [{"path": "evidence/readiness.md", "sha256": digest}]}],
            }
            inputs = {
                "profile.json": profile,
                "discovery.json": discovery,
                "manifest.json": manifest,
                "acceptance.json": catalog,
            }
            for name, value in inputs.items():
                (root / name).write_text(json.dumps(value), encoding="utf-8")
            commit_all(root, "test: prepare independent acceptance CLI repository")
            args = [
                sys.executable, "-m", "specforge", "readiness", "evaluate", "--gate", "G2",
                "--profile", "profile.json", "--discovery", "discovery.json", "--manifest", "manifest.json",
                "--acceptance-catalog", "acceptance.json", "--json",
            ]
            result = subprocess.run(args, cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20, check=False)
            escaped = subprocess.run([*args[:args.index("--acceptance-catalog")], "--acceptance-catalog", "../outside.json", "--json"], cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20, check=False)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual("PASS", next(item for item in report["checks"] if item["id"] == "G2-ACCEPTANCE-CRITERIA")["status"])
        self.assertEqual("BLOCKED", json.loads(escaped.stdout)["status"])

    def test_reference_hash_and_symlink_escape(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = init_repo(Path(temporary) / "repo")
            evidence = root / "evidence.txt"
            evidence.write_text("known evidence\n", encoding="utf-8")
            evidence_commit = commit_all(root, "test: add evidence")
            digest = hashlib.sha256(evidence.read_bytes()).hexdigest()
            good = validate_references(root, [{"path": "evidence.txt", "purpose": "test", "sha256": digest, "source_commit": evidence_commit}])
            self.assertEqual("READY", good["status"])
            missing_digest = validate_references(root, [{"path": "evidence.txt", "purpose": "test"}])
            self.assertEqual("NEEDS_REVIEW", missing_digest["status"])
            evidence.write_text("changed evidence\n", encoding="utf-8")
            dirty = validate_references(root, [{"path": "evidence.txt", "purpose": "test", "sha256": digest}])
            self.assertEqual("NEEDS_REVIEW", dirty["status"])
            commit_all(root, "test: record changed evidence")
            stale = validate_references(root, [{"path": "evidence.txt", "purpose": "test", "sha256": digest}])
            self.assertEqual("STALE", stale["status"])
            outside = Path(temporary) / "outside.txt"
            outside.write_text("outside\n", encoding="utf-8")
            link = root / "escape.txt"
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation is unavailable on this platform")
            escaped = validate_references(root, [{"path": "escape.txt", "purpose": "escape", "sha256": hashlib.sha256(b"outside\n").hexdigest()}])
            self.assertEqual("BLOCKED", escaped["status"])

    def test_historical_blob_digest_is_verified_separately_from_current_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = init_repo(Path(temporary) / "repo")
            evidence = root / "evidence.txt"
            evidence.write_bytes(b"bytes at historical source commit\n")
            source_commit = commit_all(root, "test: write source evidence")
            historical_digest = hashlib.sha256(evidence.read_bytes()).hexdigest()
            evidence.write_bytes(b"different current bytes\n")
            dirty = validate_references(root, [{"path": "evidence.txt", "purpose": "dirty historical reference", "sha256": historical_digest, "source_commit": source_commit}])
            self.assertEqual("NEEDS_REVIEW", dirty["status"])
            self.assertEqual(historical_digest, dirty["references"][0]["source_sha256"])
            commit_all(root, "test: update evidence bytes")
            declared_digest = hashlib.sha256(evidence.read_bytes()).hexdigest()
            report = validate_references(root, [{"path": "evidence.txt", "purpose": "regression", "sha256": declared_digest, "source_commit": source_commit}])
        self.assertEqual("STALE", report["status"])
        self.assertEqual("STALE", report["references"][0]["status"])
        self.assertNotEqual(declared_digest, report["references"][0]["source_sha256"])


if __name__ == "__main__":
    unittest.main()
