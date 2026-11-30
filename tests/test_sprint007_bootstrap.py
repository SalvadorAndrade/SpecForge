"""Sprint 007 Bootstrap contracts and isolated project-generation fixtures."""

from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from specforge.bootstrap import _inventory_external_starter, _manifest, _path_key, _screen_external_file, _screening_review_subject, _setup_summary, apply_bootstrap_plan, create_bootstrap_plan, validate_bootstrap_plan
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

    def existing_project_plan(self, *, approval_id: str) -> tuple[dict, Path, str]:
        destination = Path(self.profile["destination"])
        destination.mkdir(parents=True)
        (destination / "user-data.txt").write_text("preserve user data\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(destination), "init", "--quiet", "--initial-branch=main"], check=True)
        _git(destination, "config", "user.name", "Existing Project")
        _git(destination, "config", "user.email", "existing@example.invalid")
        _git(destination, "add", "--all")
        _git(destination, "commit", "--quiet", "-m", "existing project baseline")
        self.profile["existing_project"] = True
        self.profile["destination_policy"] = "EXISTING_ADDITIVE"
        self.profile["initial_git_baseline"] = False
        self.write_profile()
        plan = self.create_plan()
        approval = self.approval(approval_id=approval_id, action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        return plan, destination, approval


class Sprint007BootstrapTests(BootstrapFixture):
    def test_bootstrap_apply_cli_emits_json_after_successful_materialization(self) -> None:
        plan = self.create_plan()
        plan_path = self.temp_root / "bootstrap-plan.json"
        plan_path.write_bytes(canonical_json(plan))

        missing_approval = subprocess.run(
            [sys.executable, "-m", "specforge", "bootstrap", "apply", "--input", str(plan_path), "--approval", ".specforge/approvals/not-present.json", "--json"],
            cwd=self.engine_root,
            env={**os.environ, "PYTHONPATH": os.pathsep.join(filter(None, [str(SOURCE_ROOT / "src"), os.environ.get("PYTHONPATH", "")]))},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False, timeout=60,
        )
        self.assertEqual(5, missing_approval.returncode, missing_approval.stderr + missing_approval.stdout)
        blocked_report = json.loads(missing_approval.stdout)
        self.assertEqual("BLOCKED", blocked_report["status"])
        self.assertFalse(Path(plan["destination"]).exists())

        approval = self.approval(
            approval_id="bootstrap-cli-json",
            action="bootstrap.apply",
            scope=["bootstrap:apply"],
            destination=plan["destination"],
            subject_digest=plan["plan_digest"],
        )
        applied = subprocess.run(
            [sys.executable, "-m", "specforge", "bootstrap", "apply", "--input", str(plan_path), "--approval", approval, "--json"],
            cwd=self.engine_root,
            env={**os.environ, "PYTHONPATH": os.pathsep.join(filter(None, [str(SOURCE_ROOT / "src"), os.environ.get("PYTHONPATH", "")]))},
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False, timeout=60,
        )
        self.assertEqual(0, applied.returncode, applied.stderr + applied.stdout)
        self.assertEqual("", applied.stderr)
        report = json.loads(applied.stdout)
        self.assertEqual("APPLIED_LOCAL", report["status"])
        self.assertEqual("sample-automation", report["project_id"])
        self.assertFalse(report["execution_authorized"])
        self.assertFalse(report["apply_authorized"])

        destination = Path(plan["destination"])
        handoff_id = report["git"]["handoff_id"]
        handoff_path = report["git"]["handoff_path"]
        self.assertIsInstance(handoff_path, str)
        self.assertEqual(f".specforge/context/handoffs/{handoff_id}.json", handoff_path)
        self.assertFalse(Path(handoff_path).is_absolute())
        self.assertTrue((destination / handoff_path).is_file())

        journal_path = next(item["path"] for item in plan["derived_artifacts"] if item["generator"] == "bootstrap-operation-journal-v1")
        self.assertEqual("COMPLETE", read_json(destination / journal_path)["state"])
        commits = _git(destination, "rev-list", "--reverse", "HEAD").splitlines()
        self.assertEqual(4, len(commits))
        expected_baseline_paths = {item["path"] for item in plan["file_operations"] if item["action"] == "create"}
        baseline_paths = set(_git(destination, "ls-tree", "-r", "--name-only", commits[0]).splitlines())
        self.assertEqual(expected_baseline_paths, baseline_paths)
        self.assertEqual(_git(destination, "rev-parse", "HEAD^{tree}"), _git(destination, "write-tree"))
        self.assertEqual("", _git(destination, "status", "--porcelain"))
        self.assertEqual("READY", restore_context(destination)["status"])
        self.assertEqual("READY", audit_context(destination)["status"])
        saved_handoff = ContextStore(destination).read_handoff(handoff_id)
        self.assertIsNotNone(saved_handoff)
        self.assertEqual([], saved_handoff["allowed_operations"])

    def test_catalogs_and_packaged_sources_validate(self) -> None:
        report = validate_bootstrap_catalogs()
        self.assertEqual(report["status"], "VALID", report["errors"])
        catalogs, _ = load_bootstrap_catalogs()
        self.assertGreaterEqual(len(catalogs["starters"]["candidates"]), 20)
        empirical_candidate = next(
            item for item in catalogs["starters"]["candidates"]
            if item["id"] == "mickasmt-next-saas-stripe-starter"
        )
        self.assertEqual(empirical_candidate["status"], "needs_review")
        self.assertIsNone(empirical_candidate["advisor_candidate_ref"])
        self.assertEqual(empirical_candidate["revision"]["value"], "c6df229ae73c207e87356d5e592779c511a9b56d")
        self.assertEqual(empirical_candidate["security"], "not_assessed")
        self.assertEqual(empirical_candidate["cost"]["state"], "unknown")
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
            self.assertEqual(set(package["dependencies"]), {"react", "react-dom"})
            self.assertEqual(set(package["devDependencies"]), {"@types/react", "@types/react-dom", "@vitejs/plugin-react", "typescript", "vite"})
            self.assertEqual(package["scripts"]["typecheck"], "tsc --noEmit")
            self.assertEqual(package["scripts"]["build"], "tsc -b && vite build")
            self.assertTrue((destination / "tsconfig.json").is_file())
            tsconfig = json.loads((destination / "tsconfig.json").read_text(encoding="utf-8"))
            self.assertIs(tsconfig["compilerOptions"]["strict"], True)
            dependency_inventory = {item["name"]: item["group"] for item in plan["setup"]["dependencies"]}
            self.assertEqual(dependency_inventory["react"], "runtime")
            self.assertEqual(dependency_inventory["@types/react"], "development")
            self.assertEqual(dependency_inventory["vite"], "development")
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

    def test_external_security_screening_classifies_paths_environment_and_source_without_values(self) -> None:
        cases = [
            (".env.example", b"SECRET_KEY=\n", "SAFE_REVIEWED", "environment_example_placeholder"),
            (".env.example", b"SECRET_KEY=your-secret-key\n", "SAFE_REVIEWED", "environment_example_placeholder"),
            (".env.example", b"DATABASE_URL=postgresql://user:password@host:5432/app\n", "SAFE_REVIEWED", "environment_example_placeholder"),
            (".env.example", b"STRIPE_SECRET_KEY=sk_live_abcdefghijklmnop\n", "BLOCKED", "environment_example_credential"),
            (".env.example", b"STRIPE_SECRET_KEY=staging-value-without-provenance\n", "NEEDS_REVIEW", "environment_example_value"),
            (".env.example", b'# API_SECRET=unverified-commented-value\n', "NEEDS_REVIEW", "environment_example_value"),
            (".env", b"TOKEN=\n", "BLOCKED", "credential_or_environment_file"),
            (".env.production", b"TOKEN=placeholder\n", "BLOCKED", "credential_or_environment_file"),
            ("keys/server.pem", b"not displayed", "BLOCKED", "credential_or_environment_file"),
            ("src/private.ts", b"const key = '-----BEGIN PRIVATE KEY-----';\n", "BLOCKED", "private_key_material"),
            ("src/token.ts", b"const token = 'ghp_abcdefghijklmnopqrstuvwxyz123456789012';\n", "BLOCKED", "recognized_access_token"),
            ("src/settings.json", b'{"password":"ambiguous-literal-value"}\n', "BLOCKED", "literal_credential"),
            ("src/schema.json", b'{"properties":{"password":{"type":"string","minLength":8}}}\n', "SAFE_REVIEWED", "schema_or_type_declaration"),
            ("src/schema-default.json", b'{"password":{"type":"string","default":"ambiguous-default"}}\n', "BLOCKED", "credential_default_value"),
            ("tests/empty.json", b'{"password":""}\n', "SAFE_REVIEWED", "explicit_placeholder"),
            ("tests/placeholder.json", b'{"password":"<your-secret-key>"}\n', "SAFE_REVIEWED", "explicit_placeholder"),
            ("tests/ambiguous-angle.json", b'{"password":"<active-looking-value>"}\n', "NEEDS_REVIEW", "test_path_credential_requires_review"),
            ("src/schema.ts", b"password: text('password')\n", "SAFE_REVIEWED", "schema_or_type_declaration"),
            ("src/schema.ts", b'password: text("password").default("unsafe-default")\n', "NEEDS_REVIEW", "ambiguous_credential_expression"),
            ("src/types.ts", b"password: string;\n", "SAFE_REVIEWED", "schema_or_type_declaration"),
            ("src/db.ts", b"const password = process.env.DB_PASSWORD;\n", "SAFE_REVIEWED", "credential_access_expression"),
            ("src/config.ts", b'const password = process.env.DB_PASSWORD ?? process.env.LEGACY_PASSWORD;\n', "SAFE_REVIEWED", "environment_reference_chain"),
            ("src/config.ts", b'const password = process.env.DB_PASSWORD ?? "";\n', "SAFE_REVIEWED", "empty_environment_fallback"),
            ("src/config.ts", b'...(process.env.GITHUB_TOKEN && {\n', "SAFE_REVIEWED", "conditional_environment_presence_guard"),
            ("src/config.ts", b'const secret =\n  process.env.APP_SECRET || crypto.randomUUID() + crypto.randomUUID()\nconst nextValue = true\n', "SAFE_REVIEWED", "generated_runtime_secret_fallback"),
            ("src/errorMessages.ts", b'PasswordReset: "Invalid credentials."\n', "BLOCKED", "literal_credential"),
            ("e2e/login.spec.ts", b'const password = "dummy-test-password";\n', "NEEDS_REVIEW", "test_path_credential_requires_review"),
            ("tests/fixtures/login.json", b'{"password":"arbitrary-fixture-value"}\n', "NEEDS_REVIEW", "test_path_credential_requires_review"),
            ("nested/tests/fixtures/token.json", b'{"token":"ghp_abcdefghijklmnopqrstuvwxyz123456789012"}\n', "BLOCKED", "recognized_access_token"),
            ("nested/tests/private.ts", b'const key = "-----BEGIN PRIVATE KEY-----\\nsynthetic\\n-----END PRIVATE KEY-----";\n', "BLOCKED", "private_key_material"),
            ("test-password.mock.ts", b'const password = "ambiguous-password";\n', "BLOCKED", "literal_credential"),
            ("src/fixture.ts", b'const password = "placeholder";\n', "SAFE_REVIEWED", "explicit_placeholder"),
            ("src/ambiguous-angle.ts", b'const password = "<active-looking-value>";\n', "BLOCKED", "literal_credential"),
            ("src/fixture.test.ts", b'const password = "";\n', "SAFE_REVIEWED", "empty_test_credential"),
            ("tests/nested/seed.ts", b'user.password = "seed-default-123";\n', "BLOCKED", "default_seed_credential"),
            ("src/config.ts", b'const password = process.env.DB_PASSWORD || "fallback-pass";\n', "NEEDS_REVIEW", "ambiguous_credential_expression"),
            ("src/config.ts", b'const password = condition ? process.env.DB_PASSWORD : "fallback-pass";\n', "NEEDS_REVIEW", "ambiguous_credential_expression"),
            ("src/config.ts", b'const password = process.env.DB_PASSWORD + "suffix";\n', "NEEDS_REVIEW", "ambiguous_credential_expression"),
            ("src/config.ts", b'const password = `${process.env.DB_PASSWORD}-suffix`;\n', "NEEDS_REVIEW", "ambiguous_credential_expression"),
            ("src/config.ts", b'const password = getPassword("literal-pass");\n', "NEEDS_REVIEW", "ambiguous_credential_expression"),
            ("src/config.ts", b'const password = hash("literal-pass");\n', "NEEDS_REVIEW", "ambiguous_credential_expression"),
            ("src/config.ts", b'const password = process.env.DB_PASSWORD ?? getDefault();\n', "NEEDS_REVIEW", "ambiguous_credential_expression"),
            ("src/config.ts", b'const password =\n  buildPassword();\n', "NEEDS_REVIEW", "ambiguous_credential_expression"),
            ("src/config.ts", b'// password = "possibly-active-value"\n', "NEEDS_REVIEW", "commented_credential_material"),
            ("src/config.ts", b"const password = 'local-value-123';\n", "BLOCKED", "literal_credential"),
            ("src/config.ts", b"const dbPassword = 'local-value-123';\n", "BLOCKED", "literal_credential"),
            ("src/config.ts", b"// password = 'commented-unverified-value'\n", "NEEDS_REVIEW", "commented_credential_material"),
            ("prisma/seed.ts", b"user: { password: 'seed-pass-123' }\n", "BLOCKED", "default_seed_credential"),
            (".env.example", b"export SECRET_KEY=$(cat /tmp/key)\n", "BLOCKED", "environment_example_syntax"),
            (".env.example", b'SECRET_KEY="$(cat /tmp/key)"\n', "BLOCKED", "environment_example_syntax"),
        ]
        for path, content, disposition, category in cases:
            with self.subTest(path=path, category=category):
                findings = _screen_external_file(path, content)
                finding = next((item for item in findings if item["disposition"] == disposition and item["category"] == category), None)
                self.assertIsNotNone(finding, findings)
                serialized = json.dumps(findings)
                self.assertNotIn("sk_live_abcdefghijklmnop", serialized)
                self.assertNotIn("ghp_abcdefghijklmnopqrstuvwxyz123456789012", serialized)
                self.assertNotIn("local-value-123", serialized)
                self.assertNotIn("seed-pass-123", serialized)

        package_dependency = _screen_external_file("packages/server/package.json", b'{"dependencies":{"jsonwebtoken":"^9.0.2"},"devDependencies":{"@types/jsonwebtoken":"^9.0.3"}}\n')
        self.assertFalse(any(item["disposition"] == "BLOCKED" for item in package_dependency), package_dependency)

    def test_generated_python_readme_command_uses_normalized_package_and_runs(self) -> None:
        self.profile = self.make_profile(project_id="billing-data-lab-api", project_type="automation")
        self.profile["discovery"]["project"]["name"] = "Billing Data Lab + API!"
        self.write_profile()
        plan = self.create_plan()
        self.assertEqual(plan["status"], "PLANNED", plan.get("errors"))
        result = self.apply_plan(plan)
        self.assertEqual(result["status"], "APPLIED_LOCAL", result.get("errors"))
        destination = Path(result["destination"])
        package_name = "billing_data_lab_api"
        self.assertTrue((destination / f"src/{package_name}/cli.py").is_file())
        project = (destination / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn(f'billing-data-lab-api = "{package_name}.cli:main"', project)
        readme = (destination / "README.md").read_text(encoding="utf-8")
        command_line = next(line for line in readme.splitlines() if line.startswith("PYTHONPATH=src python -m "))
        parts = shlex.split(command_line)
        self.assertEqual(parts[:4], ["PYTHONPATH=src", "python", "-m", f"{package_name}.cli"])
        environment = {**os.environ, "PYTHONPATH": "src"}
        executed = subprocess.run([sys.executable, *parts[2:]], cwd=destination, env=environment, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
        self.assertEqual(executed.returncode, 0, executed.stdout)
        self.assertEqual(executed.stdout.strip(), "normalized 1 data rows")
        self.assertTrue((destination / "output/result.csv").is_file())
        tests_line = next(line for line in readme.splitlines() if line.startswith("PYTHONPATH=src python -m unittest"))
        test_parts = shlex.split(tests_line)
        tested = subprocess.run([sys.executable, *test_parts[2:]], cwd=destination, env=environment, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
        self.assertEqual(tested.returncode, 0, tested.stdout)

    def test_test_path_context_never_weakens_exact_screening_review_binding(self) -> None:
        first = _screen_external_file("nested/tests/login.fixture.ts", b'const password = "fixture-pass-1";\n')[0]
        changed = _screen_external_file("nested/tests/login.fixture.ts", b'const password = "fixture-pass-2";\n')[0]
        self.assertEqual(first["disposition"], "NEEDS_REVIEW")
        self.assertEqual(first["source_context"], "test_path")
        self.assertNotEqual(first["file_sha256"], changed["file_sha256"])
        self.assertNotEqual(
            _screening_review_subject("https://github.com/example/repo.git", "a" * 40, first, "SAFE_REVIEWED"),
            _screening_review_subject("https://github.com/example/repo.git", "a" * 40, changed, "SAFE_REVIEWED"),
        )

    def test_test_path_scoped_review_does_not_survive_source_revision_or_digest_change(self) -> None:
        source_root, source_data, _commit = self._reviewable_external_source(env_bytes=b"SECRET_KEY=your-secret-key\n")
        test_source = source_root / "tests/fixtures/login.fixture.ts"
        test_source.parent.mkdir(parents=True)
        test_source.write_text('const password = "fixture-value-needs-review";\n', encoding="utf-8")
        _git(source_root, "add", "tests/fixtures/login.fixture.ts")
        _git(source_root, "commit", "--quiet", "-m", "add synthetic test fixture")
        source_data["expected_commit"] = _git(source_root, "rev-parse", "HEAD")
        repository = "https://github.com/nextjs/saas-starter.git"
        initial = _inventory_external_starter(self.engine_root, source_data, repository, project_id="sample-automation")
        finding = next(item for item in initial[4] if item["path"] == "tests/fixtures/login.fixture.ts")
        self.assertEqual(finding["disposition"], "NEEDS_REVIEW")
        self._approve_external_finding(source_data, source_data["expected_commit"], finding, "test-path-exact-review")
        reviewed = _inventory_external_starter(self.engine_root, source_data, repository, project_id="sample-automation")
        self.assertFalse(any("requires exact scoped review at tests/fixtures/login.fixture.ts" in error for error in reviewed[3]), reviewed[3])

        test_source.write_text('const password = "changed-fixture-value";\n', encoding="utf-8")
        _git(source_root, "add", "tests/fixtures/login.fixture.ts")
        _git(source_root, "commit", "--quiet", "-m", "change reviewed test fixture")
        source_data["expected_commit"] = _git(source_root, "rev-parse", "HEAD")
        changed = _inventory_external_starter(self.engine_root, source_data, repository, project_id="sample-automation")
        self.assertTrue(any("requires exact scoped review at tests/fixtures/login.fixture.ts" in error for error in changed[3]), changed[3])

    def test_external_screening_is_revalidated_before_apply(self) -> None:
        source_root, source_data, commit = self._reviewable_external_source(env_bytes=b"STRIPE_SECRET_KEY=your-secret-key\n")
        repo = "https://github.com/nextjs/saas-starter.git"
        inventory, _files, digest, errors, findings = _inventory_external_starter(
            self.engine_root, source_data, repo, project_id="screening-revalidation"
        )
        self.assertEqual(errors, [])
        self.assertTrue(inventory)
        self.profile = self.make_profile(project_id="screening-revalidation", project_type="saas")
        self.profile["generation_profile_id"] = "external-starter-passthrough"
        self.profile["selections"]["starter"] = {"state": "selected", "candidate_id": "nextjs-saas-starter"}
        source_data.update({
            "inventory_sha256": digest,
            "license_evidence": ".specforge/evidence/license-review.txt",
            "license_evidence_sha256": "",
            "approval_reference": ".specforge/approvals/starter-import.json",
        })
        license_path = self.engine_root / source_data["license_evidence"]
        license_path.write_text("Synthetic pinned MIT review evidence.\n", encoding="utf-8")
        source_data["license_evidence_sha256"] = sha256_bytes(license_path.read_bytes())
        source_data["inventory_sha256"] = digest
        source_data["approval_reference"] = self.approval(
            approval_id="starter-import",
            action="bootstrap.starter.import",
            scope=["component:nextjs-saas-starter", "starter:import"],
            destination="project:screening-revalidation",
            subject_digest=digest,
        )
        self.profile["source_starter"] = source_data
        self.write_profile()
        plan = self.create_plan()
        self.assertEqual(plan["status"], "PLANNED", plan.get("errors"))

        (source_root / ".env.example").write_bytes(b"STRIPE_SECRET_KEY=sk_live_abcdefghijklmnop\n")
        _git(source_root, "add", ".env.example")
        _git(source_root, "commit", "--quiet", "-m", "introduce blocked credential finding")
        result = self.apply_plan(plan)
        self.assertIn(result["status"], {"STALE", "BLOCKED"})
        self.assertFalse(result["write_performed"])
        self.assertFalse(Path(plan["destination"]).exists())
        self.assertNotIn("sk_live_abcdefghijklmnop", json.dumps(result))

    def _reviewable_external_source(self, *, env_bytes: bytes = b"STRIPE_SECRET_KEY=unclassified-value\n") -> tuple[Path, dict[str, object], str]:
        source_root = self.temp_root / "reviewable-upstream"
        source_root.mkdir()
        subprocess.run(["git", "-C", str(source_root), "init", "--quiet", "--initial-branch=main"], check=True)
        _git(source_root, "config", "user.name", "Synthetic upstream")
        _git(source_root, "config", "user.email", "upstream@example.invalid")
        _git(source_root, "remote", "add", "origin", "https://github.com/nextjs/saas-starter.git")
        (source_root / "LICENSE").write_text("Synthetic license fixture.\n", encoding="utf-8")
        (source_root / "README.md").write_text("Synthetic source review fixture.\n", encoding="utf-8")
        (source_root / ".env.example").write_bytes(env_bytes)
        _git(source_root, "add", "--all")
        _git(source_root, "commit", "--quiet", "-m", "synthetic source revision")
        commit = _git(source_root, "rev-parse", "HEAD")
        source_data: dict[str, object] = {"candidate_id": "nextjs-saas-starter", "path": str(source_root), "expected_commit": commit, "inventory_sha256": None}
        return source_root, source_data, commit

    def _approve_external_finding(self, source_data: dict[str, object], commit: str, finding: dict[str, object], approval_id: str) -> str:
        binding = _screening_review_subject("https://github.com/nextjs/saas-starter.git", commit, finding, "SAFE_REVIEWED")
        digest = sha256_bytes(canonical_json(binding))
        scope = [
            "component:nextjs-saas-starter",
            f"source-revision:{commit}",
            f"finding-path:{finding['path']}",
            f"finding-category:{finding['category']}",
            "finding-disposition:SAFE_REVIEWED",
        ]
        reference = self.approval(approval_id=approval_id, action="bootstrap.starter.finding.review", scope=scope, destination=f"project:{self.profile['discovery']['project']['id']}", subject_digest=digest)
        source_data["screening_reviews"] = [{
            "path": finding["path"], "file_sha256": finding["file_sha256"],
            "finding_category": finding["category"], "disposition": "SAFE_REVIEWED", "approval_reference": reference,
        }]
        return reference

    def test_external_screening_review_is_bound_to_exact_path_digest_and_revision(self) -> None:
        source_root, source_data, commit = self._reviewable_external_source()
        repo = "https://github.com/nextjs/saas-starter.git"
        initial = _inventory_external_starter(self.engine_root, source_data, repo, project_id=self.profile["discovery"]["project"]["id"])
        self.assertTrue(any("requires exact scoped review" in error for error in initial[3]))
        finding = next(item for item in initial[4] if item["disposition"] == "NEEDS_REVIEW")
        self._approve_external_finding(source_data, commit, finding, "exact-screen-review")
        reviewed = _inventory_external_starter(self.engine_root, source_data, repo, project_id=self.profile["discovery"]["project"]["id"])
        self.assertEqual(reviewed[3], [])
        self.assertTrue(any(item["review_status"] == "DECLARATION_VALID_AUTHENTICITY_UNVERIFIED" for item in reviewed[4]))

        (source_root / ".env.example").write_bytes(b"STRIPE_SECRET_KEY=changed-unclassified-value\n")
        _git(source_root, "add", ".env.example")
        _git(source_root, "commit", "--quiet", "-m", "change screened environment artifact")
        source_data["expected_commit"] = _git(source_root, "rev-parse", "HEAD")
        changed_digest = _inventory_external_starter(self.engine_root, source_data, repo, project_id=self.profile["discovery"]["project"]["id"])
        self.assertTrue(any("requires exact scoped review" in error for error in changed_digest[3]))

        (source_root / ".env.example").write_bytes(b"STRIPE_SECRET_KEY=unclassified-value\n")
        (source_root / "README.md").write_text("Changed source revision with original screened bytes.\n", encoding="utf-8")
        _git(source_root, "add", "--all")
        _git(source_root, "commit", "--quiet", "-m", "change pinned source revision")
        source_data["expected_commit"] = _git(source_root, "rev-parse", "HEAD")
        changed_revision = _inventory_external_starter(self.engine_root, source_data, repo, project_id=self.profile["discovery"]["project"]["id"])
        self.assertTrue(any("requires exact scoped review" in error for error in changed_revision[3]))

    def test_blocked_source_secret_cannot_be_overridden_by_review_record(self) -> None:
        source_root, source_data, commit = self._reviewable_external_source(env_bytes=b"TOKEN=ghp_abcdefghijklmnopqrstuvwxyz123456789012\n")
        result = _inventory_external_starter(self.engine_root, source_data, "https://github.com/nextjs/saas-starter.git", project_id=self.profile["discovery"]["project"]["id"])
        finding = next(item for item in result[4] if item["disposition"] == "BLOCKED")
        self._approve_external_finding(source_data, commit, finding, "must-not-override-blocked")
        result = _inventory_external_starter(self.engine_root, source_data, "https://github.com/nextjs/saas-starter.git", project_id=self.profile["discovery"]["project"]["id"])
        self.assertTrue(any("blocked sensitive material" in error for error in result[3]))
        self.assertEqual(next(item for item in result[4] if item["disposition"] == "BLOCKED")["effective_disposition"], "BLOCKED")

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
        self.assertEqual(plan["integration_strategy"], "ARCHIVE")
        self.assertEqual(plan["setup"]["application_root"], ".specforge/upstream/nextjs-saas-starter")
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

    def test_project_root_strategy_preserves_upstream_files_and_records_nested_dependencies(self) -> None:
        source_root, source_data, _ = self._reviewable_external_source(env_bytes=b"TOKEN=\n")
        (source_root / "package.json").write_text(json.dumps({"name": "external-saas", "dependencies": {"react": "19.0.0"}, "devDependencies": {"typescript": "5.8.0"}}) + "\n", encoding="utf-8")
        (source_root / "pnpm-lock.yaml").write_text("lockfileVersion: '9.0'\n", encoding="utf-8")
        (source_root / ".gitignore").write_text("*.upstream-local\n.env*\n!.env.example\n.env.*\n", encoding="utf-8")
        (source_root / ".env.example").write_text("DATABASE_URL=\n", encoding="utf-8")
        (source_root / "THIRD_PARTY_NOTICES.md").write_text("Upstream attribution notice.\n", encoding="utf-8")
        _git(source_root, "add", "--all")
        _git(source_root, "commit", "--quiet", "-m", "add root package inventory")
        commit = _git(source_root, "rev-parse", "HEAD")
        source_data["expected_commit"] = commit
        inventory_result = _inventory_external_starter(self.engine_root, source_data, "https://github.com/nextjs/saas-starter.git", project_id="synthetic-project-root")
        self.assertEqual(inventory_result[3], [])
        source_data["inventory_sha256"] = inventory_result[2]

        self.profile = self.make_profile(project_id="synthetic-project-root", project_type="saas")
        self.profile["schema_version"] = "1.1.0"
        self.profile["destination_policy"] = "ABSENT_NEW"
        self.profile["generation_profile_id"] = "external-starter-passthrough"
        self.profile["selections"]["starter"] = {"state": "selected", "candidate_id": "nextjs-saas-starter"}
        self.profile["source_starter"] = {
            **source_data, "integration_strategy": "PROJECT_ROOT",
            "license_evidence": ".specforge/evidence/project-root-license.txt",
            "license_evidence_sha256": "0" * 64,
            "approval_reference": ".specforge/approvals/project-root-import.json",
        }
        self.profile["destination"] = str(self.temp_root / "project-root-output")
        license_evidence = self.engine_root / ".specforge/evidence/project-root-license.txt"
        license_evidence.write_text("Synthetic license review reference.\n", encoding="utf-8")
        self.profile["source_starter"]["license_evidence_sha256"] = sha256_bytes(license_evidence.read_bytes())
        self.write_profile()
        import_approval = self.approval(
            approval_id="project-root-import", action="bootstrap.starter.import",
            scope=["component:nextjs-saas-starter", "starter:import"],
            destination="project:synthetic-project-root", subject_digest=inventory_result[2],
        )
        self.profile["source_starter"]["approval_reference"] = import_approval
        self.write_profile()
        plan = self.create_plan()
        self.assertEqual(plan["status"], "PLANNED", plan.get("errors"))
        self.assertEqual(plan["integration_strategy"], "PROJECT_ROOT")
        self.assertEqual(plan["setup"]["application_root"], "project_root")
        self.assertIn("pnpm-lock.yaml", [item["path"] for item in plan["setup"]["native_lockfiles"]])
        result = self.apply_plan(plan)
        self.assertEqual(result["status"], "APPLIED_LOCAL", result.get("errors"))
        destination = Path(result["destination"])
        self.assertEqual((destination / "README.md").read_text(encoding="utf-8"), "Synthetic source review fixture.\n")
        self.assertEqual(json.loads((destination / "package.json").read_text(encoding="utf-8"))["name"], "external-saas")
        self.assertTrue((destination / "LICENSE").is_file())
        self.assertEqual((destination / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8"), "Upstream attribution notice.\n")
        project_ignore = (destination / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("*.upstream-local", project_ignore)
        self.assertIn("node_modules/", project_ignore)
        self.assertEqual(len(project_ignore), len(set(project_ignore)))
        self.assertEqual((destination / ".env.example").read_text(encoding="utf-8"), "DATABASE_URL=\n")
        tracked = subprocess.check_output(["git", "-C", str(destination), "ls-files", "--error-unmatch", ".env.example"], text=True).strip()
        self.assertEqual(tracked, ".env.example")
        self.assertTrue((destination / "docs/specforge/README.md").is_file())
        self.assertTrue((destination / "docs/specforge/THIRD_PARTY_NOTICES.md").is_file())
        self.assertTrue((destination / "AGENTS.md").is_file())
        self.assertFalse((destination / ".specforge/upstream/nextjs-saas-starter").exists())
        self.assertFalse((destination / ".git/config").read_text(encoding="utf-8").find("nextjs/saas-starter") >= 0)
        lock = read_json(destination / ".specforge/lock.json")
        self.assertEqual(lock["integration_strategy"], "PROJECT_ROOT")
        self.assertEqual(lock["source_inventory_sha256"], inventory_result[2])
        self.assertTrue(any(item["kind"] == "ui" and item["state"] == "SELECTED" for item in lock["components"]))
        self.assertFalse(lock["dependency_inventory"]["installed"])
        self.assertEqual(lock["dependency_inventory"]["resolved_versions"], "UNKNOWN")
        self.assertTrue(any(item["path"] == "package.json" and item["sha256"] == sha256_bytes((destination / "package.json").read_bytes()) for item in lock["dependency_inventory"]["manifest_inventory"]))
        self.assertEqual(lock["dependency_inventory"]["native_lockfiles"][0]["sha256"], sha256_bytes((destination / "pnpm-lock.yaml").read_bytes()))
        journal_path = next(item["path"] for item in plan["derived_artifacts"] if item["generator"] == "bootstrap-operation-journal-v1")
        journal = read_json(destination / journal_path)
        self.assertEqual(journal["state"], "COMPLETE")
        self.assertFalse(journal["pending_stages"])

    def test_dependency_inventory_is_bounded_and_disambiguates_workspaces(self) -> None:
        files = {
            "package.json": json.dumps({"workspaces": ["apps/*"], "dependencies": {"react": "^19"}}).encode(),
            "apps/web/package.json": json.dumps({"name": "web", "dependencies": {"shared": "workspace:*"}, "devDependencies": {"vite": "^6"}}).encode(),
            "apps/admin/package.json": json.dumps({"name": "admin", "dependencies": {"shared": "workspace:*", "react": "^19"}}).encode(),
            "pnpm-lock.yaml": b"lockfileVersion: '9.0'\n",
            "node_modules/ignored/package.json": b"{}",
        }
        summary = _setup_summary(files, integration_strategy="PROJECT_ROOT")
        react = [item for item in summary["dependencies"] if item["name"] == "react"]
        self.assertEqual({item["manifest_path"] for item in react}, {"package.json", "apps/admin/package.json"})
        self.assertEqual(len(summary["workspace_declarations"]), 1)
        self.assertEqual(summary["native_lockfiles"][0]["path"], "pnpm-lock.yaml")
        self.assertNotIn("node_modules/ignored/package.json", summary["dependency_manifests"])
        self.assertFalse(summary["installed"])
        self.assertEqual({item["state"] for item in summary["dependencies"]}, {"DECLARED"})

    def test_approval_stage_input_mutation_returns_stale_without_materializing(self) -> None:
        plan = self.create_plan()
        reference = self.approval(approval_id="mutation-after-approval", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module.validate_approval
        calls = 0
        def mutate_after_first(*args, **kwargs):
            nonlocal calls
            result = original(*args, **kwargs)
            calls += 1
            if calls == 1:
                self.profile["discovery"]["project"]["objective"] = "mutated between validations"
                self.write_profile()
            return result
        with patch("specforge.bootstrap.validate_approval", side_effect=mutate_after_first):
            result = apply_bootstrap_plan(self.engine_root, plan, reference)
        self.assertEqual(result["status"], "STALE")
        self.assertFalse(result["write_performed"])
        self.assertFalse(Path(plan["destination"]).exists())

    def test_discovery_and_manifest_mutations_during_staging_are_stale(self) -> None:
        for changed_input in ("discovery", "manifest"):
            with self.subTest(changed_input=changed_input):
                self.profile = self.make_profile(project_id=f"mutated-{changed_input}")
                self.write_profile()
                plan = self.create_plan()
                reference = self.approval(approval_id=f"mutation-{changed_input}", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
                from specforge import bootstrap as bootstrap_module
                original = bootstrap_module._write_file_at
                mutated = False

                def mutate_after_stage_write(root_fd, relative, data, created_files, created_dirs):
                    nonlocal mutated
                    result = original(root_fd, relative, data, created_files, created_dirs)
                    if not mutated:
                        if changed_input == "discovery":
                            self.profile["discovery"]["project"]["objective"] = "changed during staging"
                        else:
                            self.profile["manifest"] = {"schema_version": "1.0.0", "project": {"id": "different-project"}}
                        self.write_profile()
                        mutated = True
                    return result

                with patch("specforge.bootstrap._write_file_at", side_effect=mutate_after_stage_write):
                    result = apply_bootstrap_plan(self.engine_root, plan, reference)
                self.assertEqual(result["status"], "STALE")
                self.assertFalse(result["write_performed"])
                self.assertFalse(Path(plan["destination"]).exists())

    def test_catalog_digest_change_during_staging_is_stale(self) -> None:
        plan = self.create_plan()
        reference = self.approval(approval_id="catalog-race", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        from specforge import bootstrap as bootstrap_module
        from specforge import bootstrap_catalogs as bootstrap_catalogs_module
        original_write = bootstrap_module._write_file_at
        original_read = bootstrap_catalogs_module._read_resource
        changed = False

        def trigger_change(root_fd, relative, data, created_files, created_dirs):
            nonlocal changed
            result = original_write(root_fd, relative, data, created_files, created_dirs)
            changed = True
            return result

        def changed_catalog(path):
            value, raw = original_read(path)
            return value, raw + b" " if changed and path == "catalogs/generation-profiles.v1.json" else raw

        with patch("specforge.bootstrap._write_file_at", side_effect=trigger_change), patch("specforge.bootstrap_catalogs._read_resource", side_effect=changed_catalog):
            result = apply_bootstrap_plan(self.engine_root, plan, reference)
        self.assertEqual(result["status"], "STALE")
        self.assertFalse(result["write_performed"])
        self.assertFalse(Path(plan["destination"]).exists())

    def test_approval_revocation_during_staging_blocks_publication(self) -> None:
        plan = self.create_plan()
        reference = self.approval(approval_id="revoked-during-stage", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module.validate_approval
        calls = 0

        def revoke_before_publication(*args, **kwargs):
            nonlocal calls
            calls += 1
            result = original(*args, **kwargs)
            return {**result, "status": "REVOKED"} if calls >= 3 else result

        with patch("specforge.bootstrap.validate_approval", side_effect=revoke_before_publication):
            result = apply_bootstrap_plan(self.engine_root, plan, reference)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["write_performed"])
        self.assertFalse(Path(plan["destination"]).exists())

    def test_destination_created_before_atomic_publication_is_never_adopted(self) -> None:
        plan = self.create_plan()
        reference = self.approval(approval_id="destination-race", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._rename_directory_noreplace
        destination = Path(plan["destination"])
        def race(source, target, **kwargs):
            destination.mkdir()
            (destination / "user.txt").write_text("concurrent owner\n", encoding="utf-8")
            return original(source, target, **kwargs)
        with patch("specforge.bootstrap._rename_directory_noreplace", side_effect=race):
            result = apply_bootstrap_plan(self.engine_root, plan, reference)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["write_performed"])
        self.assertEqual((destination / "user.txt").read_text(encoding="utf-8"), "concurrent owner\n")
        self.assertFalse((destination / ".specforge").exists())

    def test_publication_parent_replaced_with_symlink_fails_closed(self) -> None:
        plan = self.create_plan()
        reference = self.approval(approval_id="parent-symlink-race", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._rename_directory_noreplace
        destination = Path(plan["destination"])
        parent = destination.parent
        parked = parent.with_name(parent.name + "-parked")

        def replace_parent(source, target, **kwargs):
            parent.rename(parked)
            parent.symlink_to(parked, target_is_directory=True)
            return original(source, target, **kwargs)

        with patch("specforge.bootstrap._rename_directory_noreplace", side_effect=replace_parent):
            result = apply_bootstrap_plan(self.engine_root, plan, reference)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["write_performed"])
        self.assertFalse(destination.exists())
        self.assertTrue(parent.is_symlink())
        self.assertFalse(any(parked.glob(".specforge-bootstrap-stage-*")))

    def test_staging_mutation_before_publication_is_rejected_and_preserved(self) -> None:
        plan = self.create_plan()
        reference = self.approval(approval_id="stage-content-race", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._rename_directory_noreplace
        destination = Path(plan["destination"])
        stage_paths: list[Path] = []

        def mutate_before_publish(source, target, **kwargs):
            stage_paths.append(Path(source))
            (Path(source) / "README.md").write_text("unapproved concurrent content\n", encoding="utf-8")
            return original(source, target, **kwargs)

        with patch("specforge.bootstrap._rename_directory_noreplace", side_effect=mutate_before_publish):
            result = apply_bootstrap_plan(self.engine_root, plan, reference)
        self.assertEqual(result["status"], "PARTIAL_ROLLBACK")
        self.assertFalse(result["write_performed"])
        self.assertTrue(result["recovery_required"])
        self.assertFalse(destination.exists())
        self.assertEqual(len(stage_paths), 1)
        self.assertTrue((stage_paths[0] / "README.md").is_file())
        self.assertEqual((stage_paths[0] / "README.md").read_text(encoding="utf-8"), "unapproved concurrent content\n")

    def test_template_mutation_after_plan_makes_materialization_stale(self) -> None:
        plan = self.create_plan()
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._resource
        def changed(path):
            value = original(path)
            if path == "templates/python-local-automation/README.md":
                return value + b"\nUnapproved content mutation.\n"
            return value
        with patch("specforge.bootstrap._resource", side_effect=changed):
            result = validate_bootstrap_plan(self.engine_root, plan)
        self.assertEqual(result["status"], "STALE")
        self.assertFalse(Path(plan["destination"]).exists())

    def test_revoked_apply_approval_after_first_check_blocks_without_writes(self) -> None:
        plan = self.create_plan()
        reference = self.approval(approval_id="revoked-before-stage", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module.validate_approval
        calls = 0
        def revoke_on_second(*args, **kwargs):
            nonlocal calls
            calls += 1
            result = original(*args, **kwargs)
            if calls >= 2:
                return {**result, "status": "REVOKED"}
            return result
        with patch("specforge.bootstrap.validate_approval", side_effect=revoke_on_second):
            result = apply_bootstrap_plan(self.engine_root, plan, reference)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["write_performed"])
        self.assertFalse(Path(plan["destination"]).exists())

    def test_tampered_planned_file_digest_is_invalid_even_with_recomputed_plan_digest(self) -> None:
        plan = self.create_plan()
        plan["file_operations"][0]["sha256"] = "0" * 64
        plan["plan_digest"] = sha256_bytes(canonical_json({key: value for key, value in plan.items() if key != "plan_digest"}))
        result = validate_bootstrap_plan(self.engine_root, plan)
        self.assertEqual(result["status"], "STALE")
        self.assertFalse(Path(plan["destination"]).exists())

        strategy_plan = self.create_plan()
        strategy_plan["integration_strategy"] = "PROJECT_ROOT"
        strategy_plan["plan_digest"] = sha256_bytes(canonical_json({key: value for key, value in strategy_plan.items() if key != "plan_digest"}))
        self.assertEqual(validate_bootstrap_plan(self.engine_root, strategy_plan)["status"], "STALE")

    def test_concurrent_identical_file_is_not_adopted_or_overwritten(self) -> None:
        plan, destination, approval = self.existing_project_plan(approval_id="concurrent-identical")
        self.assertEqual(plan["status"], "PLANNED", plan.get("errors"))
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._write_file_at
        destination_info = destination.stat()
        injected = False
        injected_data = b""
        def create_identical(root_fd, relative, data, created_files, created_dirs):
            nonlocal injected, injected_data
            info = os.fstat(root_fd)
            if not injected and (info.st_dev, info.st_ino) == (destination_info.st_dev, destination_info.st_ino) and relative == ".gitignore":
                (destination / relative).write_bytes(data)
                injected_data = data
                injected = True
            return original(root_fd, relative, data, created_files, created_dirs)
        with patch("specforge.bootstrap._write_file_at", side_effect=create_identical):
            result = apply_bootstrap_plan(self.engine_root, plan, approval)
        self.assertIn(result["status"], {"ROLLED_BACK", "PARTIAL_ROLLBACK"})
        self.assertTrue(injected)
        self.assertEqual((destination / ".gitignore").read_bytes(), injected_data)
        self.assertEqual((destination / "user-data.txt").read_text(encoding="utf-8"), "preserve user data\n")

    def test_rollback_preserves_concurrently_modified_created_file(self) -> None:
        plan, destination, approval = self.existing_project_plan(approval_id="concurrent-modified")
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._write_file_at
        destination_info = destination.stat()
        def create_then_modify(root_fd, relative, data, created_files, created_dirs):
            info = os.fstat(root_fd)
            result = original(root_fd, relative, data, created_files, created_dirs)
            if (info.st_dev, info.st_ino) == (destination_info.st_dev, destination_info.st_ino) and relative.endswith(".json") and "/operations/bootstrap/" in relative:
                target = destination / relative
                target.write_text("concurrent modification\n", encoding="utf-8")
                raise OSError("injected failure after concurrent journal modification")
            return result
        with patch("specforge.bootstrap._write_file_at", side_effect=create_then_modify):
            result = apply_bootstrap_plan(self.engine_root, plan, approval)
        self.assertEqual(result["status"], "PARTIAL_ROLLBACK")
        journal_paths = list(destination.glob(".specforge/operations/bootstrap/*.json"))
        self.assertEqual(len(journal_paths), 1)
        self.assertEqual(journal_paths[0].read_text(encoding="utf-8"), "concurrent modification\n")
        self.assertTrue(result["write_performed"])
        self.assertTrue(result["recovery_required"])

    def test_rollback_preserves_concurrent_symlink_replacement(self) -> None:
        plan, destination, approval = self.existing_project_plan(approval_id="concurrent-symlink")
        outside = self.temp_root / "outside-sentinel.txt"
        outside.write_text("preserve external target\n", encoding="utf-8")
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._write_file_at
        destination_info = destination.stat()
        def replace_with_symlink(root_fd, relative, data, created_files, created_dirs):
            info = os.fstat(root_fd)
            result = original(root_fd, relative, data, created_files, created_dirs)
            if (info.st_dev, info.st_ino) == (destination_info.st_dev, destination_info.st_ino) and relative.endswith(".json") and "/operations/bootstrap/" in relative:
                target = destination / relative
                target.unlink()
                target.symlink_to(outside)
                raise OSError("injected symlink replacement")
            return result
        with patch("specforge.bootstrap._write_file_at", side_effect=replace_with_symlink):
            result = apply_bootstrap_plan(self.engine_root, plan, approval)
        self.assertEqual(result["status"], "PARTIAL_ROLLBACK")
        journal = next(destination.glob(".specforge/operations/bootstrap/*.json"))
        self.assertTrue(journal.is_symlink())
        self.assertEqual(outside.read_text(encoding="utf-8"), "preserve external target\n")

    def test_unsupported_no_replace_primitive_fails_before_publication(self) -> None:
        plan = self.create_plan()
        reference = self.approval(approval_id="unsupported-publish", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        with patch("specforge.bootstrap._rename_directory_noreplace", side_effect=ContextError("unsupported primitive")):
            result = apply_bootstrap_plan(self.engine_root, plan, reference)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["write_performed"])
        self.assertFalse(Path(plan["destination"]).exists())

    def test_failure_after_publication_preserves_recovery_journal_and_partial_project(self) -> None:
        plan = self.create_plan()
        approval = self.approval(approval_id="partial-after-publication", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._git_run
        def fail_commit(root, arguments, **kwargs):
            if "commit" in arguments:
                raise ContextError("injected Git commit failure")
            return original(root, arguments, **kwargs)
        with patch("specforge.bootstrap._git_run", side_effect=fail_commit):
            result = apply_bootstrap_plan(self.engine_root, plan, approval)
        self.assertEqual(result["status"], "PARTIAL_INITIALIZATION")
        self.assertTrue(result["write_performed"])
        self.assertTrue(result["recovery_required"])
        destination = Path(plan["destination"])
        self.assertTrue((destination / ".git").is_dir())
        journal_path = next(item["path"] for item in plan["derived_artifacts"] if item["generator"] == "bootstrap-operation-journal-v1")
        journal = read_json(destination / journal_path)
        self.assertEqual(journal["state"], "FILES_MATERIALIZED")
        self.assertIn("local_git_baseline", journal["pending_stages"])


    def test_git_stage_refuses_materialized_file_changed_before_staging(self) -> None:
        plan = self.create_plan()
        approval = self.approval(approval_id="git-prestage-mutation", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        destination = Path(plan["destination"])
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._stage_approved_git_file
        changed = False

        def mutate_before_stage(root, path, data, record):
            nonlocal changed
            if not changed:
                (destination / "README.md").write_text("unapproved after materialization\n", encoding="utf-8")
                changed = True
            return original(root, path, data, record)

        with patch("specforge.bootstrap._stage_approved_git_file", side_effect=mutate_before_stage):
            result = apply_bootstrap_plan(self.engine_root, plan, approval)
        self.assertEqual(result["status"], "PARTIAL_INITIALIZATION")
        self.assertTrue(result["recovery_required"])
        self.assertTrue(changed)
        self.assertEqual((destination / "README.md").read_text(encoding="utf-8"), "unapproved after materialization\n")
        self.assertFalse(subprocess.run(["git", "-C", str(destination), "rev-parse", "--verify", "HEAD"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0)

    def test_git_stage_rechecks_file_changed_during_staging(self) -> None:
        plan = self.create_plan()
        approval = self.approval(approval_id="git-midstage-mutation", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        destination = Path(plan["destination"])
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._stage_approved_git_file
        changed = False

        def mutate_during_stage(root, path, data, record):
            nonlocal changed
            result = original(root, path, data, record)
            if not changed:
                (destination / "README.md").write_text("concurrent content kept\n", encoding="utf-8")
                changed = True
            return result

        with patch("specforge.bootstrap._stage_approved_git_file", side_effect=mutate_during_stage):
            result = apply_bootstrap_plan(self.engine_root, plan, approval)
        self.assertEqual(result["status"], "PARTIAL_INITIALIZATION")
        self.assertTrue(result["recovery_required"])
        self.assertEqual((destination / "README.md").read_text(encoding="utf-8"), "concurrent content kept\n")
        self.assertFalse(subprocess.run(["git", "-C", str(destination), "rev-parse", "--verify", "HEAD"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0)

    def test_git_index_rejects_unplanned_paths_and_content(self) -> None:
        from specforge import bootstrap as bootstrap_module
        for mutation in ("path", "content"):
            with self.subTest(mutation=mutation):
                self.profile = self.make_profile(project_id=f"index-mutation-{mutation}")
                self.write_profile()
                plan = self.create_plan()
                approval = self.approval(approval_id=f"git-index-{mutation}", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
                destination = Path(plan["destination"])
                original = bootstrap_module._stage_approved_git_file
                injected = False

                def inject_after_exact_paths(root, path, data, record):
                    nonlocal injected
                    result = original(root, path, data, record)
                    if not injected and path == max(item["path"] for item in plan["file_operations"] if item["action"] == "create"):
                        if mutation == "path":
                            payload = b"unexpected path\n"
                            object_id = bootstrap_module._git_run(root, ["hash-object", "-w", "--no-filters", "--stdin"], input_data=payload).decode("ascii").strip()
                            bootstrap_module._git_run(root, ["update-index", "--add", "--cacheinfo", f"100644,{object_id},unapproved.txt"])
                        else:
                            payload = b"unapproved index content\n"
                            object_id = bootstrap_module._git_run(root, ["hash-object", "-w", "--no-filters", "--stdin"], input_data=payload).decode("ascii").strip()
                            bootstrap_module._git_run(root, ["update-index", "--add", "--cacheinfo", f"100644,{object_id},README.md"])
                        injected = True
                    return result

                with patch("specforge.bootstrap._stage_approved_git_file", side_effect=inject_after_exact_paths):
                    result = apply_bootstrap_plan(self.engine_root, plan, approval)
                self.assertEqual(result["status"], "PARTIAL_INITIALIZATION")
                self.assertTrue(result["recovery_required"])
                self.assertTrue(injected)
                self.assertFalse(subprocess.run(["git", "-C", str(destination), "rev-parse", "--verify", "HEAD"], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0)

    def test_existing_preserved_file_change_is_not_staged_or_rolled_back(self) -> None:
        plan, destination, approval = self.existing_project_plan(approval_id="preserved-git-mutation")
        original_user_data = destination / "user-data.txt"
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._stage_approved_git_file
        changed = False

        def mutate_preserved_file(root, path, data, record):
            nonlocal changed
            result = original(root, path, data, record)
            if not changed:
                original_user_data.write_text("user edit preserved\n", encoding="utf-8")
                changed = True
            return result

        baseline = _git(destination, "rev-parse", "HEAD")
        with patch("specforge.bootstrap._stage_approved_git_file", side_effect=mutate_preserved_file):
            result = apply_bootstrap_plan(self.engine_root, plan, approval)
        self.assertEqual(result["status"], "PARTIAL_INITIALIZATION")
        self.assertTrue(result["recovery_required"])
        self.assertEqual(original_user_data.read_text(encoding="utf-8"), "user edit preserved\n")
        self.assertEqual(_git(destination, "rev-parse", "HEAD"), baseline)

    def test_git_blob_transformation_is_rejected_against_approved_bytes(self) -> None:
        plan = self.create_plan()
        approval = self.approval(approval_id="git-transform-mismatch", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        destination = Path(plan["destination"])
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._stage_approved_git_file
        transformed = False

        def transform_staged_blob(root, path, data, record):
            nonlocal transformed
            mode, object_id = original(root, path, data, record)
            if path == "README.md":
                replacement = data.replace(b"Synthetic", b"Transformed", 1)
                object_id = bootstrap_module._git_run(root, ["hash-object", "-w", "--no-filters", "--stdin"], input_data=replacement).decode("ascii").strip()
                bootstrap_module._git_run(root, ["update-index", "--add", "--cacheinfo", f"100644,{object_id},{path}"])
                transformed = True
                return "100644", object_id
            return mode, object_id

        with patch("specforge.bootstrap._stage_approved_git_file", side_effect=transform_staged_blob):
            result = apply_bootstrap_plan(self.engine_root, plan, approval)
        self.assertEqual(result["status"], "PARTIAL_INITIALIZATION")
        self.assertTrue(result["recovery_required"])
        self.assertTrue(transformed)
        generated_readme = (destination / "README.md").read_bytes()
        self.assertTrue(generated_readme.startswith(b"# Synthetic automation"))
        self.assertNotIn(b"Transformed", generated_readme)

    def test_index_change_after_tree_verification_preserves_mismatched_commit(self) -> None:
        plan = self.create_plan()
        approval = self.approval(approval_id="git-postverify-index-change", action="bootstrap.apply", scope=["bootstrap:apply"], destination=plan["destination"], subject_digest=plan["plan_digest"])
        destination = Path(plan["destination"])
        from specforge import bootstrap as bootstrap_module
        original = bootstrap_module._git_run
        injected = False

        def mutate_index_at_commit(root, arguments, **kwargs):
            nonlocal injected
            if not injected and "commit" in arguments and "chore: initialize project scaffold" in arguments:
                payload = b"unapproved after tree verification\n"
                object_id = original(root, ["hash-object", "-w", "--no-filters", "--stdin"], input_data=payload).decode("ascii").strip()
                original(root, ["update-index", "--add", "--cacheinfo", f"100644,{object_id},late-unapproved.txt"])
                injected = True
            return original(root, arguments, **kwargs)

        with patch("specforge.bootstrap._git_run", side_effect=mutate_index_at_commit):
            result = apply_bootstrap_plan(self.engine_root, plan, approval)
        self.assertEqual(result["status"], "PARTIAL_INITIALIZATION")
        self.assertTrue(result["recovery_required"])
        self.assertTrue(result["baseline_commit_preserved"])
        self.assertTrue(injected)
        head = _git(destination, "rev-parse", "HEAD")
        self.assertEqual(_git(destination, "show", "HEAD:late-unapproved.txt"), "unapproved after tree verification")
        self.assertNotEqual(head, "")
        self.assertTrue(Path(destination / ".specforge/operations/bootstrap").is_dir())

    def test_exact_git_baseline_and_journal_commits_follow_derived_recipes(self) -> None:
        plan = self.create_plan()
        result = self.apply_plan(plan)
        self.assertEqual(result["status"], "APPLIED_LOCAL", result.get("errors"))
        destination = Path(result["destination"])
        commits = _git(destination, "rev-list", "--reverse", "HEAD").splitlines()
        self.assertEqual(len(commits), 4)
        journal_path = next(item["path"] for item in plan["derived_artifacts"] if item["generator"] == "bootstrap-operation-journal-v1")
        changed = [set(_git(destination, "diff-tree", "--no-commit-id", "--name-only", "-r", commit).splitlines()) for commit in commits]
        self.assertEqual(changed[1], {journal_path})
        self.assertEqual(changed[2], {
            f".specforge/context/checkpoints/{result['git']['checkpoint_id']}.json",
            ".specforge/context/current.json",
            f".specforge/context/handoffs/{result['git']['handoff_id']}.json",
            "docs/operations/checkpoint.md",
        })
        self.assertEqual(changed[3], {journal_path})
        journal = read_json(destination / journal_path)
        self.assertEqual(journal["state"], "COMPLETE")
        self.assertEqual(_git(destination, "rev-parse", "HEAD^{tree}"), _git(destination, "write-tree"))


if __name__ == "__main__":
    unittest.main()
