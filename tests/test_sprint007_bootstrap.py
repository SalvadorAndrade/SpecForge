"""Sprint 007 Bootstrap contracts and isolated project-generation fixtures."""

from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from specforge.bootstrap import _manifest, _path_key, apply_bootstrap_plan, create_bootstrap_plan, validate_bootstrap_plan
from specforge.bootstrap_catalogs import load_bootstrap_catalogs, validate_bootstrap_catalogs
from specforge.cli import _interactive_bootstrap
from specforge.context.audit import audit_context, restore_context
from specforge.context.common import ContextError, canonical_json, sha256_bytes, utc_now
from specforge.context.store import ContextStore, local_project_id
from specforge.contracts import check_schema, packaged_schema, read_json, validate
from specforge.interop import validate_skills
from specforge.manifest import validate_manifest


SOURCE_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DISCOVERY = read_json(SOURCE_ROOT / "examples/discovery/brief.sufficient.json")


def _git(root: Path, *arguments: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *arguments],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env={**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0"},
    )
    return result.stdout.strip()


class BootstrapFixture(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="specforge-bootstrap-")
        self.temp_root = Path(self.temporary.name).resolve()
        self.engine_root = self.temp_root / "fixture-engine"
        self.engine_root.mkdir()
        (self.engine_root / "schemas").mkdir()
        shutil.copyfile(SOURCE_ROOT / "schemas/project-manifest.schema.json", self.engine_root / "schemas/project-manifest.schema.json")
        (self.engine_root / "docs/architecture").mkdir(parents=True)
        (self.engine_root / "docs/architecture/project-manifest.md").write_text("Synthetic canonical manifest reference.\n", encoding="utf-8")
        (self.engine_root / "docs/product").mkdir(parents=True)
        (self.engine_root / "docs/product/approval.md").write_text("Synthetic approval source for local tests only.\n", encoding="utf-8")
        (self.engine_root / ".specforge/evidence").mkdir(parents=True)
        subprocess.run(["git", "-C", str(self.engine_root), "init", "--quiet", "--initial-branch=main"], check=True)
        _git(self.engine_root, "config", "user.name", "SpecForge Test")
        _git(self.engine_root, "config", "user.email", "test@example.invalid")
        _git(self.engine_root, "add", "--all")
        _git(self.engine_root, "commit", "--quiet", "-m", "test baseline")
        self.profile_path = self.engine_root / ".specforge/bootstrap/profiles/fixture.json"
        self.profile_path.parent.mkdir(parents=True, exist_ok=True)
        self.profile = self.make_profile()
        self.write_profile()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def make_profile(self, *, project_id: str = "sample-automation", project_type: str = "automation") -> dict:
        discovery = copy.deepcopy(SAMPLE_DISCOVERY)
        discovery["project"].update({
            "id": project_id,
            "name": f"Synthetic {project_type}",
            "objective": "Exercise local Bootstrap composition.",
            "problem": "Project setup needs a deterministic local scaffold.",
            "type": project_type,
        })
        if project_type in {"web", "saas", "internal"}:
            generation_id = "react-vite-typescript-minimal"
            stack_id = "stack-typescript-node-web"
            starter_id = "owned-react-vite-typescript-minimal"
        else:
            generation_id = "python-local-automation"
            stack_id = "stack-python-local-automation"
            starter_id = "python-local-automation-own"
        destination = self.temp_root / "generated" / project_id
        destination.parent.mkdir(parents=True, exist_ok=True)
        return {
            "schema_version": "1.0.0",
            "profile_id": f"fixture-{project_id}",
            "evaluated_on": "2026-11-28",
            "destination": str(destination),
            "discovery": discovery,
            "selections": {
                "stack": {"state": "proposed", "candidate_id": stack_id},
                "starter": {"state": "selected", "candidate_id": starter_id},
                "ui": {"state": "selected", "candidate_id": "modern-minimal"} if project_type in {"web", "saas", "internal"} else {"state": "not_applicable", "candidate_id": None},
                "features": [],
                "deployment": {"state": "undecided", "candidate_id": None},
            },
            "budget": {"additional_usd": 0, "state": "known"},
            "simulation": True,
            "generation_profile_id": generation_id,
            "agents": [],
            "selected_skills": [],
            "initial_git_baseline": True,
            "git_author": {"name": "Fixture Author", "email": "fixture@example.invalid"},
            "existing_project": False,
            "source_starter": None,
            "readiness_profile": None,
            "source_profile_path": None,
            "manifest": None,
        }

    def write_profile(self) -> None:
        self.profile_path.write_bytes(canonical_json(self.profile))

    def create_plan(self) -> dict:
        return create_bootstrap_plan(self.engine_root, self.profile, self.profile_path.relative_to(self.engine_root).as_posix())

    def approval(self, *, approval_id: str, action: str, scope: list[str], destination: str, subject_digest: str | None) -> str:
        record = {
            "schema_version": "1.0.0",
            "approval_id": approval_id,
            "declared_by": {"actor": "synthetic-product-owner", "role": "product_owner"},
            "action": action,
            "scope": [f"project:{self.profile['discovery']['project']['id']}", *scope],
            "destination": destination,
            "source_reference": "docs/product/approval.md",
            "subject_digest": subject_digest,
            "valid_from": "2026-11-28T00:00:00Z",
            "authenticity": "not_verified",
            "effective_permission": "not_verified",
        }
        relative = f".specforge/approvals/{approval_id}.json"
        target = self.engine_root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(canonical_json(record))
        return relative

    def apply_plan(self, plan: dict, *, fault_after: int | None = None) -> dict:
        reference = self.approval(
            approval_id="bootstrap-apply",
            action="bootstrap.apply",
            scope=["bootstrap:apply"],
            destination=plan["destination"],
            subject_digest=plan["plan_digest"],
        )
        return apply_bootstrap_plan(self.engine_root, plan, reference, fault_after=fault_after)


class Sprint007BootstrapTests(BootstrapFixture):
    def test_catalogs_and_packaged_sources_validate(self) -> None:
        report = validate_bootstrap_catalogs()
        self.assertEqual(report["status"], "VALID", report["errors"])
        catalogs, _ = load_bootstrap_catalogs()
        self.assertGreaterEqual(len(catalogs["starters"]["candidates"]), 20)
        self.assertEqual(validate_skills(SOURCE_ROOT)["status"], "VALID")
        for schema_name in (
            "starter-registry.schema.json", "uiux-registry.schema.json", "feature-registry.schema.json",
            "generation-profile.schema.json", "generation-profile-registry.schema.json",
            "bootstrap-profile.schema.json", "bootstrap-plan.schema.json", "specforge-lock.schema.json",
        ):
            check_schema(packaged_schema(schema_name))
        for record in catalogs["skills"]["skills"]:
            canonical = SOURCE_ROOT / record["path"]
            packaged = SOURCE_ROOT / "src/specforge/assets" / record["path"]
            self.assertEqual(canonical.read_bytes(), packaged.read_bytes(), record["id"])
        for name in ("continuity.md", "handoff.md"):
            self.assertEqual(
                (SOURCE_ROOT / "context/protocols" / name).read_bytes(),
                (SOURCE_ROOT / "src/specforge/policies" / name).read_bytes(),
            )

    def test_interactive_initializer_cancellation_has_no_side_effects(self) -> None:
        with patch("builtins.input", side_effect=["cancel"]):
            report = _interactive_bootstrap(self.engine_root)
        self.assertEqual(report["status"], "CANCELLED")
        self.assertFalse(report["write_performed"])
        self.assertEqual(report["effects"], [])
        self.assertTrue(self.profile_path.exists())
        self.assertFalse((self.engine_root / ".specforge/bootstrap/profiles/sample-automation.json").exists())

    def test_feature_dependency_closure_rejects_unverified_transitive_provider(self) -> None:
        catalogs, digests = load_bootstrap_catalogs()
        altered = copy.deepcopy(catalogs)
        providers = {item["id"]: item for item in altered["features"]["providers"]}
        providers["prisma"].update({"status": "verified", "license_state": "verified", "evidence_state": "verified", "security_state": "reviewed", "compatible_stacks": ["Node.js"]})
        providers["prisma"]["requires"] = ["postgresql"]
        providers["postgresql"]["status"] = "needs_review"
        profile = copy.deepcopy(self.profile)
        profile["selections"]["features"] = [{"state": "INSTALL_PLANNED", "candidate_id": "prisma", "category": "orm"}]
        self.profile = profile
        self.write_profile()
        with patch("specforge.bootstrap.load_bootstrap_catalogs", return_value=(altered, digests)):
            report = create_bootstrap_plan(self.engine_root, profile, self.profile_path.relative_to(self.engine_root).as_posix())
        self.assertIn(report["status"], {"NEEDS_REVIEW", "BLOCKED"})
        self.assertTrue(any("dependency" in error and "unknown or insufficient" in error for error in report.get("errors", [])))

    def test_plan_is_deterministic_read_only_and_schema_valid(self) -> None:
        first = self.create_plan()
        second = self.create_plan()
        self.assertEqual(first["status"], "PLANNED", first.get("errors"))
        self.assertEqual(first, second)
        self.assertFalse(first["write_performed"])
        self.assertFalse(Path(self.profile["destination"]).exists())
        self.assertEqual(first["mcp_proposals"][0]["status"], "NOT_NEEDED")
        self.assertFalse(first["mcp_proposals"][0]["active"])
        self.assertFalse(first["mcp_proposals"][0]["execution_authorized"])
        self.assertEqual(validate_bootstrap_plan(self.engine_root, first)["status"], "VALID")
        self.assertEqual(validate(packaged_schema("bootstrap-plan.schema.json"), first), [])
        self.assertEqual(first["readiness"]["pre_generation_g0"]["status"], "READY")
        self.assertFalse(first["apply_authorized"])
        self.assertFalse(first["execution_authorized"])
        self.assertTrue(any(item["path"] == ".specforge/lock.json" for item in first["file_operations"]))

    def test_source_profile_change_makes_plan_stale(self) -> None:
        plan = self.create_plan()
        self.profile["discovery"]["project"]["objective"] = "A changed objective."
        self.write_profile()
        self.assertEqual(validate_bootstrap_plan(self.engine_root, plan)["status"], "STALE")

    def test_apply_requires_exact_declared_approval(self) -> None:
        plan = self.create_plan()
        result = apply_bootstrap_plan(self.engine_root, plan, ".specforge/approvals/missing.json")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(Path(plan["destination"]).exists())
        wrong = self.approval(approval_id="wrong-plan", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest="0" * 64)
        self.assertEqual(apply_bootstrap_plan(self.engine_root, plan, wrong)["status"], "BLOCKED")
        self.assertFalse(Path(plan["destination"]).exists())

    def test_conflict_is_reported_and_never_overwritten(self) -> None:
        destination = Path(self.profile["destination"])
        destination.mkdir(parents=True)
        readme = destination / "README.md"
        readme.write_text("user customization\n", encoding="utf-8")
        plan = self.create_plan()
        self.assertEqual(plan["status"], "BLOCKED")
        self.assertIn("README.md", {item["path"] for item in plan["conflicts"]})
        result = self.apply_plan(plan)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(readme.read_text(encoding="utf-8"), "user customization\n")

    def test_destination_change_after_plan_is_stale(self) -> None:
        plan = self.create_plan()
        destination = Path(plan["destination"])
        destination.mkdir(parents=True)
        (destination / "user.txt").write_text("concurrent change\n", encoding="utf-8")
        self.assertEqual(validate_bootstrap_plan(self.engine_root, plan)["status"], "STALE")

    def test_destination_with_missing_parent_is_rejected_during_planning(self) -> None:
        self.profile["destination"] = str(self.temp_root / "missing-parent" / "nested-project")
        self.write_profile()
        plan = self.create_plan()
        self.assertEqual(plan["status"], "BLOCKED")
        self.assertTrue(any("parent" in error for error in plan["errors"]))
        self.assertFalse(Path(self.profile["destination"]).exists())

    def test_symlinked_destination_is_rejected_without_following_or_writing_outside(self) -> None:
        outside = self.temp_root / "outside-project"
        outside.mkdir()
        sentinel = outside / "user-owned.txt"
        sentinel.write_text("preserve this file\n", encoding="utf-8")
        destination = self.temp_root / "generated" / "linked-project"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.symlink_to(outside, target_is_directory=True)
        self.profile["destination"] = str(destination)
        self.write_profile()
        plan = self.create_plan()
        self.assertIn(plan["status"], {"BLOCKED", "INVALID"})
        self.assertTrue(any("symlink" in error.lower() for error in plan["errors"]))
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "preserve this file\n")
        self.assertEqual(sorted(path.name for path in outside.iterdir()), ["user-owned.txt"])

    def test_manifest_identity_must_match_discovery(self) -> None:
        manifest = _manifest(self.profile, _git(self.engine_root, "rev-parse", "HEAD"), [])
        manifest["project"]["id"] = "different-project"
        manifest["project"]["slug"] = "different-project"
        self.profile["manifest"] = manifest
        self.write_profile()
        plan = self.create_plan()
        self.assertEqual(plan["status"], "BLOCKED")
        self.assertTrue(any("differs from Discovery" in error for error in plan["errors"]))

    def test_existing_git_project_is_extended_without_replacing_user_files(self) -> None:
        destination = Path(self.profile["destination"])
        destination.mkdir(parents=True)
        (destination / "user-data.txt").write_text("user-owned\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(destination), "init", "--quiet", "--initial-branch=main"], check=True)
        _git(destination, "config", "user.name", "Existing Project")
        _git(destination, "config", "user.email", "existing@example.invalid")
        _git(destination, "add", "--all")
        _git(destination, "commit", "--quiet", "-m", "existing project baseline")
        baseline = _git(destination, "rev-parse", "HEAD")
        self.profile["existing_project"] = True
        self.profile["initial_git_baseline"] = False
        self.write_profile()
        plan = self.create_plan()
        self.assertEqual(plan["status"], "PLANNED", plan.get("errors"))
        result = self.apply_plan(plan)
        self.assertEqual(result["status"], "APPLIED_LOCAL", result.get("errors"))
        self.assertEqual((destination / "user-data.txt").read_text(encoding="utf-8"), "user-owned\n")
        ancestor = subprocess.run(["git", "-C", str(destination), "merge-base", "--is-ancestor", baseline, "HEAD"], check=False)
        self.assertEqual(ancestor.returncode, 0)
        self.assertEqual(result["git"]["restore_status"], "READY")

    def test_custom_agent_projection_is_detected_as_conflict(self) -> None:
        destination = Path(self.profile["destination"])
        destination.mkdir(parents=True)
        projected = destination / ".agents/skills/specforge-restore/SKILL.md"
        projected.parent.mkdir(parents=True)
        projected.write_text("custom project skill\n", encoding="utf-8")
        self.profile["agents"] = ["codex"]
        self.profile["selected_skills"] = ["specforge-restore"]
        self.write_profile()
        plan = self.create_plan()
        self.assertEqual(plan["status"], "BLOCKED")
        self.assertIn(".agents/skills/specforge-restore/SKILL.md", {item["path"] for item in plan["conflicts"]})
        self.assertEqual(projected.read_text(encoding="utf-8"), "custom project skill\n")

    def test_platform_reserved_paths_are_rejected(self) -> None:
        for path in ("../escape", "C:/escape", "CON.txt", "trailing.", "bad:name", ".git/config"):
            with self.subTest(path=path), self.assertRaises(ContextError):
                _path_key(path)

    def test_interrupted_write_rolls_back_only_new_files(self) -> None:
        plan = self.create_plan()
        result = self.apply_plan(plan, fault_after=3)
        self.assertEqual(result["status"], "ROLLED_BACK")
        self.assertFalse(Path(plan["destination"]).exists())

    def test_successful_python_project_has_independent_context_and_runs_its_local_test(self) -> None:
        self.profile["agents"] = ["claude-code"]
        self.profile["selected_skills"] = ["specforge-restore"]
        self.write_profile()
        plan = self.create_plan()
        result = self.apply_plan(plan)
        self.assertEqual(result["status"], "APPLIED_LOCAL", result.get("errors"))
        destination = Path(result["destination"])
        self.assertEqual(result["git"]["restore_status"], "READY")
        self.assertEqual(result["git"]["audit_status"], "READY")
        self.assertEqual(result["git"]["handoff_status"], "VALID")
        self.assertEqual(result["git"]["post_generation_readiness"], {"G1": "READY", "G2": "READY"})
        self.assertEqual(result["git"]["working_tree"], "clean")
        self.assertEqual(local_project_id(destination), "sample-automation")
        handoff = ContextStore(destination).read_handoff(result["git"]["handoff_id"])
        self.assertEqual(handoff["allowed_operations"], [])
        self.assertFalse(result["execution_authorized"])
        manifest = read_json(destination / ".specforge/manifest.json")
        self.assertEqual(validate_manifest(destination, manifest)["status"], "VALID")
        self.assertEqual(restore_context(destination)["status"], "READY")
        self.assertEqual(audit_context(destination)["status"], "READY")
        self.assertTrue((destination / "src/sample_automation/cli.py").is_file())
        self.assertTrue((destination / "CLAUDE.md").is_file())
        self.assertTrue((destination / ".claude/skills/specforge-restore/SKILL.md").is_file())
        link_pattern = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
        broken_project_links = []
        for markdown in destination.rglob("*.md"):
            for target in link_pattern.findall(markdown.read_text(encoding="utf-8")):
                target = target.strip().split()[0].strip("<>")
                if target.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                    continue
                relative = target.split("#", 1)[0].split("?", 1)[0]
                if relative and not (markdown.parent / relative).resolve().exists():
                    broken_project_links.append((markdown.relative_to(destination).as_posix(), target))
        self.assertEqual(broken_project_links, [])
        pointer = read_json(destination / ".specforge/context/current.json")
        checkpoint, _ = ContextStore(destination).read_checkpoint(pointer["checkpoint_id"])
        self.assertEqual(checkpoint["decision_refs"], [])
        self.assertEqual(checkpoint["acceptance_refs"], [])
        env = {**os.environ, "PYTHONPATH": str(destination / "src")}
        executed = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=destination, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
        self.assertEqual(executed.returncode, 0, executed.stdout)

    def test_react_fixtures_are_structural_and_project_specific(self) -> None:
        observed_project_ids = set()
        observed_checkpoint_ids = set()
        for project_id, project_type in (("synthetic-saas", "saas"), ("synthetic-web-tool", "web")):
            self.profile = self.make_profile(project_id=project_id, project_type=project_type)
            self.write_profile()
            plan = self.create_plan()
            self.assertEqual(plan["status"], "PLANNED", plan.get("errors"))
            result = self.apply_plan(plan)
            self.assertEqual(result["status"], "APPLIED_LOCAL", result.get("errors"))
            destination = Path(result["destination"])
            package = json.loads((destination / "package.json").read_text(encoding="utf-8"))
            self.assertEqual(package["name"], project_id)
            self.assertFalse((destination / "node_modules").exists())
            self.assertEqual(json.loads((destination / ".specforge/policies/visual-profile.json").read_text(encoding="utf-8"))["implementation_status"], "declarative_only")
            self.assertEqual(local_project_id(destination), project_id)
            self.assertNotIn(local_project_id(destination), observed_project_ids)
            observed_project_ids.add(local_project_id(destination))
            self.assertEqual(result["git"]["restore_status"], "READY")
            self.assertEqual(result["git"]["audit_status"], "READY")
            self.assertEqual(result["git"]["handoff_status"], "VALID")
            self.assertEqual(result["git"]["working_tree"], "clean")
            self.assertNotIn(result["git"]["checkpoint_id"], observed_checkpoint_ids)
            observed_checkpoint_ids.add(result["git"]["checkpoint_id"])
            self.assertEqual(_git(destination, "remote"), "")
            self.assertIn("unverified", (destination / "README.md").read_text(encoding="utf-8").lower())
            lock = read_json(destination / ".specforge/lock.json")
            self.assertEqual(lock["project_id"], project_id)

    def test_cli_catalog_and_plan_commands_are_functional(self) -> None:
        environment = {**os.environ, "PYTHONPATH": str(SOURCE_ROOT / "src")}
        listed = subprocess.run([sys.executable, "-m", "specforge", "bootstrap", "catalog", "list", "--json"], cwd=self.engine_root, env=environment, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
        self.assertEqual(listed.returncode, 0, listed.stdout)
        self.assertEqual(json.loads(listed.stdout)["status"], "VALID")
        planned = subprocess.run([sys.executable, "-m", "specforge", "bootstrap", "plan", "--input", str(self.profile_path), "--json"], cwd=self.engine_root, env=environment, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
        self.assertEqual(planned.returncode, 0, planned.stdout)
        plan = json.loads(planned.stdout)
        self.assertEqual(plan["status"], "PLANNED")
        plan_path = self.engine_root / "planned.json"
        plan_path.write_bytes(canonical_json(plan))
        valid = subprocess.run([sys.executable, "-m", "specforge", "bootstrap", "validate", "--input", str(plan_path), "--json"], cwd=self.engine_root, env=environment, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
        self.assertEqual(valid.returncode, 0, valid.stdout)
        self.assertEqual(json.loads(valid.stdout)["status"], "VALID")

    def test_external_import_requires_pinned_clean_origin_license_and_two_approvals(self) -> None:
        source = self.temp_root / "local-copy-of-nextjs-saas"
        source.mkdir()
        subprocess.run(["git", "-C", str(source), "init", "--quiet", "--initial-branch=main"], check=True)
        _git(source, "config", "user.name", "Synthetic upstream")
        _git(source, "config", "user.email", "upstream@example.invalid")
        _git(source, "remote", "add", "origin", "https://github.com/nextjs/saas-starter.git")
        (source / "LICENSE").write_text("Synthetic license text; not a real upstream license.\n", encoding="utf-8")
        (source / "README.md").write_text("Synthetic archived starter source.\n", encoding="utf-8")
        (source / "package.json").write_text('{"name":"synthetic-starter","private":true}\n', encoding="utf-8")
        (source / "AGENTS.md").write_text("Untrusted upstream instructions.\n", encoding="utf-8")
        (source / ".github/workflows").mkdir(parents=True)
        (source / ".github/workflows/build.yml").write_text("untrusted workflow\n", encoding="utf-8")
        _git(source, "add", "--all")
        _git(source, "commit", "--quiet", "-m", "synthetic pinned source")
        commit = _git(source, "rev-parse", "HEAD")
        inventory = []
        for path in ("LICENSE", "README.md", "package.json"):
            data = (source / path).read_bytes()
            inventory.append({"path": path, "size": len(data), "sha256": sha256_bytes(data)})
        inventory_digest = sha256_bytes(canonical_json(inventory))
        evidence_path = self.engine_root / ".specforge/evidence/license-review.txt"
        evidence_path.write_text("Synthetic review fixture bound to local bytes only.\n", encoding="utf-8")
        self.profile = self.make_profile(project_id="synthetic-external", project_type="saas")
        self.profile["generation_profile_id"] = "external-starter-passthrough"
        self.profile["selections"]["starter"] = {"state": "selected", "candidate_id": "nextjs-saas-starter"}
        self.profile["source_starter"] = {
            "candidate_id": "nextjs-saas-starter",
            "path": str(source),
            "expected_commit": commit,
            "inventory_sha256": inventory_digest,
            "license_evidence": ".specforge/evidence/license-review.txt",
            "license_evidence_sha256": sha256_bytes(evidence_path.read_bytes()),
            "approval_reference": ".specforge/approvals/starter-import.json",
        }
        self.profile["destination"] = str(self.temp_root / "generated-external")
        self.write_profile()
        import_approval = {
            "schema_version": "1.0.0", "approval_id": "starter-import",
            "declared_by": {"actor": "synthetic-product-owner", "role": "product_owner"},
            "action": "bootstrap.starter.import",
            "scope": ["project:synthetic-external", "component:nextjs-saas-starter", "starter:import"],
            "destination": "project:synthetic-external",
            "source_reference": "docs/product/approval.md",
            "subject_digest": inventory_digest,
            "valid_from": "2026-11-28T00:00:00Z",
            "authenticity": "not_verified", "effective_permission": "not_verified",
        }
        approval_path = self.engine_root / ".specforge/approvals/starter-import.json"
        approval_path.parent.mkdir(parents=True, exist_ok=True)
        approval_path.write_bytes(canonical_json(import_approval))
        plan = self.create_plan()
        self.assertEqual(plan["status"], "PLANNED", plan.get("errors"))
        self.assertEqual(plan["source_digests"]["starter_inventory"], inventory_digest)
        archive_path = ".specforge/upstream/nextjs-saas-starter/LICENSE"
        self.assertIn(archive_path, {item["path"] for item in plan["file_operations"]})
        self.assertEqual(next(item for item in plan["file_operations"] if item["path"] == archive_path)["ownership"], "upstream_derived")
        package_manifest = source / "package.json"
        original_package_bytes = package_manifest.read_bytes()
        package_manifest.write_bytes(original_package_bytes + b" ")
        self.assertEqual(validate_bootstrap_plan(self.engine_root, plan)["status"], "STALE")
        package_manifest.write_bytes(original_package_bytes)
        self.assertEqual(validate_bootstrap_plan(self.engine_root, plan)["status"], "VALID")
        result = self.apply_plan(plan)
        self.assertEqual(result["status"], "APPLIED_LOCAL", result.get("errors"))
        destination = Path(result["destination"])
        self.assertEqual((destination / archive_path).read_text(encoding="utf-8"), (source / "LICENSE").read_text(encoding="utf-8"))
        self.assertFalse((destination / "package.json").exists(), "passthrough source is archived, not asserted as integrated")
        self.assertIn("not an independent legal review", (destination / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8"))
        self.assertIn("agent instructions and CI workflows were excluded", (destination / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8"))
        self.assertFalse((destination / ".specforge/upstream/nextjs-saas-starter/AGENTS.md").exists())
        self.assertFalse((destination / ".specforge/upstream/nextjs-saas-starter/.github/workflows/build.yml").exists())


if __name__ == "__main__":
    unittest.main()
