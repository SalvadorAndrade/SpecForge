from __future__ import annotations

import hashlib
import json
from decimal import Decimal
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from specforge.contracts import check_schema, packaged_schema
from specforge.context.audit import audit_context, restore_context
from specforge.context.common import ContextError, StoreLock
from specforge.context.handoff import create_handoff
from specforge.context.store import ContextStore, prepare_checkpoint
from specforge.context.store import local_project_id
from specforge.evidence import validate_evidence_record, validate_resource_record, validate_review_record
from specforge.git.inspector import GitInspector
from specforge.progress import calculate_progress
from specforge.record_store import RecordStore
from specforge.readiness import evaluate_readiness
from specforge.spec_engine import audit_traceability, validate_spec_records
from specforge.sprint_engine import derive_states, next_available, preview_transition, validate_scope_revision, validate_sprint_plan
from tests.helpers import commit_all, git, init_repo, checkpoint_seed


ROOT = Path(__file__).resolve().parents[1]


def prepared_root(path: Path) -> tuple[Path, str]:
    root = init_repo(path)
    commit = GitInspector(root).inspect().commit
    (root / "approval.md").write_text("Synthetic declared approval evidence.\n", encoding="utf-8")
    (root / ".specforge/records/approvals").mkdir(parents=True)
    approval = {
        "schema_version": "1.0.0", "approval_id": "synthetic-s005", "declared_by": {"actor": "Owner", "role": "product_owner"},
        "action": "sprint.approve", "scope": [f"project:{local_project_id(root)}", "sprint:S005"],
        "destination": "synthetic-local-repository", "budget": {"currency": "USD", "amount": 0},
        "source_reference": "approval.md", "valid_from": "2026-01-01T00:00:00Z",
        "authenticity": "not_verified", "effective_permission": "not_verified",
    }
    approval_path = root / ".specforge/records/approvals/sprint.json"
    approval_path.write_text(json.dumps(approval), encoding="utf-8")
    # The approval source reference must exist; its own record is test input,
    # not authenticated permission evidence.
    commit = commit_all(root, "test: persist synthetic approval")
    return root, commit


def persist_test_context(root: Path) -> tuple[str, str]:
    if GitInspector(root).inspect().working_tree != "clean":
        commit_all(root, "test: persist synthetic scope and evidence before checkpoint")
    snapshot = GitInspector(root).inspect()
    checkpoint = prepare_checkpoint(checkpoint_seed(), snapshot)
    pointer = ContextStore(root).save_checkpoint(checkpoint)
    handoff, _ = create_handoff({
        "expires_at": None,
        "source_checkpoint": {"checkpoint_id": checkpoint["checkpoint_id"]},
        "sender": {"role": "implementer", "logical_id": "synthetic-sender"},
        "recipient": {"role": "reviewer", "logical_id": "synthetic-recipient"},
        "task": "Exercise Sprint 005 G3 continuity fixture",
        "authorized_scope": ["Persist a validated local checkpoint", "Review the checkpoint"],
        "completed": ["synthetic fixture construction"], "pending": ["independent evaluation"],
        "evidence": [], "blockers": [], "constraints": ["No external operations"],
        "allowed_operations": [], "next_action": "Inspect the synthetic G3 report.",
    }, root)
    commit_all(root, "test: persist synthetic checkpoint and handoff")
    return checkpoint["checkpoint_id"], handoff["handoff_id"]


def task(identifier: str = "TASK-ONE", weight: int = 100, dependencies: list[str] | None = None) -> dict:
    return {
        "id": identifier, "revision": 1, "title": "Synthetic task", "effort_weight": weight,
        "requirement_refs": [{"id": "REQ-ONE", "revision": 1}],
        "specification_refs": [{"id": "SPEC-ONE", "revision": 1}],
        "acceptance_refs": ["AC-ONE"], "test_refs": [{"id": "TEST-ONE", "revision": 1}],
        "dependencies": dependencies or [], "assigned_role": "implementer", "assigned_actor": "Implementer", "reviewer_actors": ["Synthetic reviewer"],
        "validation_methods": ["automated"], "required_for_closure": True,
    }


def plan(root: Path, tasks: list[dict]) -> dict:
    snapshot = GitInspector(root).inspect()
    return {
        "schema_version": "1.0.0",
        "project": {"id": local_project_id(root), "repository_identity": snapshot.repository_identity},
        "sprint": {"id": "S005", "revision": 1, "title": "Synthetic sprint"},
        "scope_revision": "SCOPE-r1", "approval_reference": ".specforge/records/approvals/sprint.json",
        "integration_policy": "none", "tasks": tasks,
    }


def event(commit: str, *, event_id: str = "EVT-READY", old: str = "proposed", new: str = "ready", role: str = "product_owner", sequence: int = 1) -> dict:
    return {
        "schema_version": "1.0.0", "event_id": event_id, "entity_type": "task", "entity_id": "TASK-ONE", "sprint_id": "S005", "sequence": sequence,
        "from_state": old, "to_state": new,
        "actor": {"identity": "Owner", "role": role}, "recorded_by": {"identity": "Implementer", "role": "implementer"},
        "occurred_at": "2026-11-27T00:00:00Z", "reason": "Synthetic fixture transition", "plan_revision": 1,
        "scope_revision": "SCOPE-r1", "source_commit": commit, "evidence_refs": ([{"id": "EVD-ONE", "revision": 1}] if new == "review" else [{"id": "EVD-ONE", "revision": 1}, {"id": "REV-ONE", "revision": 1}] if new == "accepted" else []), "approval_reference": ".specforge/records/approvals/sprint.json" if new in {"approved", "closed", "cancelled", "ready"} else None,
    }


def sprint_lifecycle(commit: str) -> list[dict]:
    rows = []
    for sequence, old, new, actor, role, approval in [
        (1, "proposed", "planned", "Implementer", "implementer", None),
        (2, "planned", "approved", "Owner", "product_owner", ".specforge/records/approvals/sprint.json"),
        (3, "approved", "active", "Owner", "product_owner", None),
        (4, "active", "review", "Implementer", "implementer", None),
        (5, "review", "accepted", "Synthetic reviewer", "architect", None),
    ]:
        row = event(commit, event_id=f"EVT-SPRINT-{sequence}", old=old, new=new, role=role, sequence=sequence)
        row.update({"entity_type": "sprint", "entity_id": "S005", "actor": {"identity": actor, "role": role}, "approval_reference": approval, "evidence_refs": []})
        rows.append(row)
    return rows


def global_scope_approval(root: Path, *, action: str = "global.progress.baseline.approve", expires_at: str | None = None) -> str:
    project_id = local_project_id(root)
    record = {
        "schema_version": "1.0.0", "approval_id": "global-scope-approval",
        "declared_by": {"actor": "Owner", "role": "product_owner"},
        "action": action, "scope": [f"project:{project_id}", "milestone:MVP"],
        "destination": f"project:{project_id}", "source_reference": "approval.md",
        "valid_from": "2026-01-01T00:00:00Z", "authenticity": "not_verified", "effective_permission": "not_verified",
    }
    if expires_at is not None:
        record["expires_at"] = expires_at
    path = root / ".specforge/records/approvals/global.json"
    path.write_text(json.dumps(record), encoding="utf-8")
    return ".specforge/records/approvals/global.json"


def global_scope(root: Path, *, task_refs: list[dict] | None = None, units: list[dict] | None = None, approval_reference: str | None = None) -> dict:
    return {
        "schema_version": "1.0.0", "scope_id": "MVP", "revision": 1,
        "approval_reference": approval_reference or global_scope_approval(root),
        "units": units or [{"id": "MVP-UNIT-ONE", "effort_weight": 1, "task_refs": task_refs or [{"sprint_id": "S005", "task_id": "TASK-ONE", "revision": 1}]}],
    }


def accepted_bundle(root: Path, commit: str, sprint: dict, transitions: list[dict] | None = None) -> dict:
    try:
        RecordStore(root).read("sprints", f"{sprint['sprint']['id']}-r{sprint['sprint']['revision']}")
    except ContextError:
        RecordStore(root).save("sprints", sprint)
    project = {"id": local_project_id(root), "repository_identity": GitInspector(root).inspect().repository_identity}
    for transition in transitions or []:
        transition.setdefault("project", project)
        transition.setdefault("sprint_id", sprint["sprint"]["id"])
        if transition.get("to_state") == "accepted" and transition.get("entity_type") == "task":
            transition["actor"] = {"identity": "Synthetic reviewer", "role": "architect"}
            transition["recorded_by"] = {"identity": "Implementer", "role": "implementer"}
    readme = root / "README.md"
    readme_hash = hashlib.sha256(readme.read_bytes()).hexdigest()
    catalog = {
        "schema_version": "1.1.0", "catalog_revision": 1, "project": project,
        "criteria": [{"id": "AC-ONE", "revision": 1, "namespace": {"kind": "sprint", "scope": "S005"}, "mandatory": True,
            "validation_methods": ["automated"], "applicability": "applicable", "statement": "Synthetic criterion",
            "evidence": [{"path": "README.md", "sha256": readme_hash}],
        }],
    }
    spec_records = {
        "schema_version": "1.0.0", "project": project,
        "requirements": [{"id": "REQ-ONE", "revision": 1, "status": "approved", "description": "Synthetic must requirement", "priority": "must", "origin": {"kind": "product_owner", "reference": "approval.md"}, "scope": ["S005"], "constraints": [], "decision_refs": ["DC-022"]}],
        "specifications": [{"id": "SPEC-ONE", "revision": 1, "status": "approved", "requirement_refs": [{"id": "REQ-ONE", "revision": 1}], "expected_behavior": ["Synthetic behavior"], "functional_constraints": [], "nonfunctional_constraints": [], "cases": ["Synthetic case"], "acceptance_refs": ["AC-ONE"]}],
    }
    test_def = {"schema_version": "1.0.0", "id": "TEST-ONE", "revision": 1, "project": project, "criterion_refs": [{"id": "AC-ONE", "revision": 1}], "method": "automated", "statement": "Synthetic test execution recorded", "command": "python -m unittest", "required": True, "artifacts": ["README.md"]}
    evidence = {"schema_version": "1.0.0", "id": "EVD-ONE", "revision": 1, "project": project, "task_ref": {"id": "TASK-ONE", "revision": 1}, "requirement_refs": [{"id": "REQ-ONE", "revision": 1}], "specification_refs": [{"id": "SPEC-ONE", "revision": 1}], "criteria": [{"id": "AC-ONE", "revision": 1}], "validation_method": "automated", "outcome": "passed", "evidence_class": "execution_recorded", "actor": {"identity": "Implementer", "role": "implementer"}, "recorded_at": "2026-11-27T00:00:00Z", "source_commit": commit, "artifacts": [{"path": "README.md", "purpose": "synthetic test artifact", "sha256": readme_hash, "source_commit": commit}], "test_refs": [{"id": "TEST-ONE", "revision": 1}], "tool": "unittest", "tool_version": "stdlib", "limitations": ["Synthetic fixture only"]}
    review = {"schema_version": "1.0.0", "id": "REV-ONE", "revision": 1, "project": project, "task_ref": {"id": "TASK-ONE", "revision": 1}, "reviewer": {"identity": "Synthetic reviewer", "role": "architect"}, "implementer": {"identity": "Implementer", "role": "implementer"}, "decision": "accepted", "criteria": [{"id": "AC-ONE", "revision": 1, "decision": "accepted"}], "evidence_refs": [{"id": "EVD-ONE", "revision": 1}], "rationale": "Synthetic independent review fixture", "reviewed_at": "2026-11-27T00:00:00Z", "source_commit": commit}
    return {"schema_version": "1.0.0", "project": project, "spec_records": spec_records, "acceptance_catalog": catalog, "sprint_plan": sprint, "test_definitions": [test_def], "evidence": [evidence], "reviews": [review], "transition_events": transitions or [], "scope_revisions": [], "resource_records": []}


class Sprint005EngineTests(unittest.TestCase):
    def test_new_schemas_pass_draft_2020_12_meta_validation(self):
        for name in ("requirements-specifications.schema.json", "sprint-plan.schema.json", "scope-revision.schema.json", "transition-event.schema.json", "evidence-record.schema.json", "review-record.schema.json", "resource-execution-record.schema.json", "validation-definition.schema.json", "evaluation-bundle.schema.json", "acceptance-catalog.schema.json"):
            with self.subTest(schema=name):
                check_schema(packaged_schema(name))

    def test_record_store_is_confined_and_immutable(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, _ = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            store = RecordStore(root)
            path = store.save("sprints", sprint)
            self.assertEqual(".specforge/records/sprints/S005-r1.json", path.relative_to(root.resolve()).as_posix())
            self.assertEqual(sprint, store.read("sprints", "S005-r1"))
            with self.assertRaises(ContextError):
                store.save("sprints", sprint)
            unsafe = dict(sprint)
            unsafe["sprint"] = {"id": "../escape", "revision": 1, "title": "Unsafe"}
            with self.assertRaises(ContextError):
                store.path_for("sprints", unsafe)

    def test_sprint_plan_requires_exact_weights_and_acyclic_dependencies(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, _ = prepared_root(Path(temporary) / "repo")
            valid = validate_sprint_plan(root, plan(root, [task()]))
            self.assertEqual("VALID", valid["status"])
            wrong_weight = validate_sprint_plan(root, plan(root, [task(weight=99)]))
            self.assertEqual("INVALID", wrong_weight["status"])
            cycle = plan(root, [task("TASK-A", 50, ["TASK-B"]), task("TASK-B", 50, ["TASK-A"])])
            cyclic = validate_sprint_plan(root, cycle)
            self.assertEqual("INVALID", cyclic["status"])
            self.assertTrue(any(issue["code"] == "DEPENDENCY_CYCLE" for issue in cyclic["issues"]))

    def test_next_task_is_deterministic_and_does_not_authorize_execution(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            scope = plan(root, [task("TASK-A", 50), task("TASK-B", 50)])
            RecordStore(root).save("sprints", scope)
            events = [event(commit, event_id="EVT-A-READY")]
            events[0]["entity_id"] = "TASK-A"
            events[0]["approval_reference"] = ".specforge/records/approvals/sprint.json"
            report = next_available(scope, events, approved_scope=True, readiness_status="READY", root=root)
            self.assertEqual("BLOCKED", report["status"], "a bare READY string is not a verifiable readiness result")
            self.assertFalse(report["execution_authorized"])
            missing_readiness = next_available(scope, events, approved_scope=True)
            self.assertEqual("BLOCKED", missing_readiness["status"])

    def test_next_task_rechecks_active_sprint_dependencies_cancellations_and_resource_limits(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            scope = plan(root, [task("TASK-A", 60, ["TASK-B"]), task("TASK-B", 40)])
            RecordStore(root).save("sprints", scope)
            identity = {"gate": "G2", "context_commit": commit, "evaluation_id": "synthetic-readiness"}
            readiness = {"status": "READY", "evaluation_identity": identity}
            base_trace = {
                "status": "READY",
                "effective_plan": scope,
                "scope_resolution": {"cancelled_task_ids": []},
                "transition_history": {
                    "status": "VALID",
                    "states": {"sprint:S005": "active", "task:TASK-A": "ready", "task:TASK-B": "accepted"},
                },
                "resource_results": [],
            }
            base_progress = {"status": "CALCULATED", "tasks": [{"task_id": "TASK-B", "accepted": True}]}
            with (
                patch("specforge.readiness.evaluate_readiness", return_value=readiness),
                patch("specforge.spec_engine.audit_traceability", return_value=base_trace),
                patch("specforge.progress.calculate_progress", return_value=base_progress),
                patch("specforge.context.audit.restore_context", return_value={"status": "READY", "recovered_context": {"blockers": []}}),
            ):
                inputs = {"profile": {}, "discovery": {}, "manifest": {}}
                common = {
                    "approved_scope": True,
                    "readiness_result": readiness,
                    "readiness_inputs": inputs,
                    "root": root,
                    "evaluation_bundle": {"sprint_plan": scope},
                    "as_of": "2026-11-27T12:00:00Z",
                }
                selected = next_available(scope, [], **common)
                self.assertEqual("AVAILABLE", selected["status"], selected)
                self.assertEqual("TASK-A", selected["next_task"]["id"])
                self.assertFalse(selected["execution_authorized"])

                closed = {**base_trace, "transition_history": {**base_trace["transition_history"], "states": {"sprint:S005": "closed", "task:TASK-A": "ready", "task:TASK-B": "accepted"}}}
                with patch("specforge.spec_engine.audit_traceability", return_value=closed):
                    rejected_closed = next_available(scope, [], **common)
                self.assertEqual("SPRINT_NOT_ACTIVE", rejected_closed["issues"][0]["code"])

                stale_dependency = {**base_progress, "tasks": [{"task_id": "TASK-B", "accepted": False}]}
                with patch("specforge.progress.calculate_progress", return_value=stale_dependency):
                    no_candidate = next_available(scope, [], **common)
                self.assertEqual("NO_AVAILABLE_TASK", no_candidate["status"])

                canceled_dependency = {**base_trace, "scope_resolution": {"cancelled_task_ids": ["TASK-B"]}}
                with patch("specforge.spec_engine.audit_traceability", return_value=canceled_dependency):
                    no_canceled_dependency = next_available(scope, [], **common)
                self.assertEqual("NO_AVAILABLE_TASK", no_canceled_dependency["status"])

                resource_limit = {**base_trace, "status": "BLOCKED", "resource_results": [{"id": "AI-PLAN", "status": "BLOCKED"}]}
                with patch("specforge.spec_engine.audit_traceability", return_value=resource_limit):
                    blocked_limit = next_available(scope, [], **common)
                self.assertEqual("TRACEABILITY_NOT_READY", blocked_limit["issues"][0]["code"])

    def test_transition_defaults_to_preview_and_writes_only_when_explicit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            RecordStore(root).save("sprints", sprint)
            proposed = event(commit)
            proposed["project"] = sprint["project"]
            preview = preview_transition(root, sprint, proposed, [])
            self.assertEqual("PREVIEW_VALID", preview["status"])
            self.assertFalse(preview["event_written"])
            self.assertFalse((root / ".specforge/records/transitions/EVT-READY.json").exists())
            applied = preview_transition(root, sprint, proposed, [], apply=True)
            self.assertEqual("APPLIED_LOCAL", applied["status"], applied)
            self.assertTrue((root / ".specforge/records/transitions/EVT-READY.json").is_file())
            self.assertFalse(applied["authorization_granted"])

    def test_transition_apply_rejects_git_context_change_while_lock_is_held(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            RecordStore(root).save("sprints", sprint)
            proposed = event(commit)
            proposed["project"] = sprint["project"]

            class MutatingLock:
                def __init__(self, path):
                    self._lock = StoreLock(path)

                def __enter__(self):
                    self._lock.__enter__()
                    (root / "late-user-change.txt").write_text("concurrent user work\n", encoding="utf-8")
                    return self

                def __exit__(self, exc_type, exc, traceback):
                    return self._lock.__exit__(exc_type, exc, traceback)

            with patch("specforge.sprint_engine.StoreLock", MutatingLock):
                applied = preview_transition(root, sprint, proposed, [], apply=True)
            self.assertEqual("STALE", applied["status"], applied)
            self.assertTrue((root / "late-user-change.txt").is_file())
            self.assertFalse((root / ".specforge/records/transitions/EVT-READY.json").exists())

    def test_invalid_transition_and_self_acceptance_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            RecordStore(root).save("sprints", sprint)
            jump = event(commit, old="proposed", new="accepted", role="architect")
            jump["event_id"] = "EVT-JUMP"
            jump["project"] = sprint["project"]
            self.assertEqual("INVALID", preview_transition(root, sprint, jump, []) ["status"])
            chain = [
                event(commit, event_id="EVT-1", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-2", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-3", old="in_progress", new="review", role="implementer", sequence=3),
            ]
            for item in chain:
                item["actor"]["identity"] = "Implementer"
                item["recorded_by"]["identity"] = "Implementer"
                item["approval_reference"] = None if item["to_state"] not in {"ready"} else item["approval_reference"]
            accept = event(commit, event_id="EVT-4", old="review", new="accepted", role="architect", sequence=4)
            accept["actor"]["identity"] = "Implementer"
            self.assertEqual("BLOCKED", preview_transition(root, sprint, accept, chain)["status"])

    def test_reopening_cancelled_task_requires_a_task_scoped_product_owner_decision(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            RecordStore(root).save("sprints", sprint)
            events = [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-CANCEL", old="in_progress", new="cancelled", role="product_owner", sequence=3),
            ]
            events[1]["approval_reference"] = None
            events[1]["actor"]["identity"] = "Implementer"
            reopen = event(commit, event_id="EVT-REOPEN", old="cancelled", new="proposed", role="implementer", sequence=4)
            reopen["project"] = sprint["project"]
            reopen["approval_reference"] = None
            self.assertEqual("BLOCKED", preview_transition(root, sprint, reopen, events)["status"])
            reopen["actor"] = {"identity": "Owner", "role": "product_owner"}
            reopen["approval_reference"] = ".specforge/records/approvals/sprint.json"
            self.assertEqual("BLOCKED", preview_transition(root, sprint, reopen, events)["status"])
            (root / ".specforge/records/approvals/reopen.json").write_text(json.dumps({
                "schema_version": "1.0.0", "approval_id": "reopen-task", "declared_by": {"actor": "Owner", "role": "product_owner"},
                "action": "sprint.scope.reopen", "scope": ["project:specforge", "sprint:S005", "task:TASK-ONE"],
                "destination": "task:TASK-ONE", "source_reference": "approval.md", "valid_from": "2026-01-01T00:00:00Z",
                "authenticity": "not_verified", "effective_permission": "not_verified",
            }), encoding="utf-8")
            reopen["approval_reference"] = ".specforge/records/approvals/reopen.json"
            report = preview_transition(root, sprint, reopen, events)
            self.assertEqual("PREVIEW_VALID", report["status"], report)
            self.assertFalse(report["authorization_granted"])

    def test_derive_states_rejects_duplicate_events_and_state_chain_mismatch(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            first = event(commit)
            duplicate = dict(first)
            bad = derive_states(sprint, [first, duplicate])
            self.assertEqual("BLOCKED", bad["status"])
            self.assertTrue(bad["issues"])

    def test_spec_records_detect_mandatory_requirement_without_specification(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, _ = prepared_root(Path(temporary) / "repo")
            records = {"schema_version": "1.0.0", "project": {"id": local_project_id(root), "repository_identity": GitInspector(root).inspect().repository_identity}, "requirements": [{"id": "REQ-ONE", "revision": 1, "status": "approved", "description": "A must", "priority": "must", "origin": {"kind": "product_owner", "reference": "approval.md"}, "scope": ["sprint"], "constraints": [], "decision_refs": []}], "specifications": []}
            report = validate_spec_records(root, records, acceptance_catalog=None)
            self.assertEqual("BLOCKED", report["status"])
            self.assertIn("REQ-ONE", report["uncovered_requirement_ids"])

    def test_g3_never_grants_close_or_merge_authority_without_bundle(self):
        result = evaluate_readiness(ROOT, "G3", evaluation_bundle=None)
        self.assertEqual("BLOCKED", result["status"])
        self.assertFalse(result["authorization_granted"])
        self.assertFalse(result["close_authorized"])
        self.assertFalse(result["merge_authorized"])

    def test_global_progress_without_approved_denominator_is_unknown(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            p = plan(root, [task()])
            bundle = accepted_bundle(root, commit, p)
            report = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("UNKNOWN", report["progress"]["global_mvp_release"]["status"])
            self.assertFalse(report["authorization_granted"])

    def test_progress_acceptance_requires_current_evidence_and_independent_review(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            events = [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-REVIEW", old="in_progress", new="review", role="implementer", sequence=3),
                event(commit, event_id="EVT-ACCEPT", old="review", new="accepted", role="architect", sequence=4),
            ]
            events[1]["approval_reference"] = None
            events[2]["approval_reference"] = None
            events[3]["approval_reference"] = None
            events[1]["actor"]["identity"] = events[2]["actor"]["identity"] = "Implementer"
            events[3]["recorded_by"] = {"identity": "Implementer", "role": "implementer"}
            bundle = accepted_bundle(root, commit, sprint, events)
            result = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("100.00", result["progress"]["implementation"]["percent"])
            self.assertEqual("100.00", result["progress"]["verified"]["percent"])
            self.assertEqual("100.00", result["progress"]["accepted"]["percent"])
            self.assertEqual("READY", result["traceability_status"])

    def test_global_progress_uses_approved_scope_and_accepted_task_records(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            events = [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-REVIEW", old="in_progress", new="review", role="implementer", sequence=3),
                event(commit, event_id="EVT-ACCEPT", old="review", new="accepted", role="architect", sequence=4),
            ]
            for item in events:
                if item["event_id"] in {"EVT-START", "EVT-REVIEW", "EVT-ACCEPT"}:
                    item["approval_reference"] = None
                if item["event_id"] in {"EVT-START", "EVT-REVIEW"}:
                    item["actor"]["identity"] = "Implementer"
            bundle = accepted_bundle(root, commit, sprint, events)
            bundle["global_scope"] = global_scope(root)
            report = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            global_report = report["progress"]["global_mvp_release"]
            self.assertEqual("CALCULATED", global_report["status"], global_report)
            self.assertEqual("100.00", global_report["percent"])
            self.assertEqual("not_verified", global_report["approval_authenticity"])
            self.assertFalse(global_report["authorization_granted"])

    def test_global_progress_does_not_trust_accepted_ids_or_approval_booleans(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            bundle = accepted_bundle(root, commit, plan(root, [task()]))
            bundle["global_scope"] = {"approved": True, "accepted_unit_ids": ["MVP-UNIT-ONE"], "units": [{"id": "MVP-UNIT-ONE", "effort_weight": 1}]}
            report = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("INVALID", report["status"])
            self.assertNotIn("progress", report)

    def test_global_progress_is_unknown_when_scope_references_other_sprints(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            bundle = accepted_bundle(root, commit, plan(root, [task()]))
            bundle["global_scope"] = global_scope(root, task_refs=[{"sprint_id": "S004", "task_id": "TASK-ONE", "revision": 1}])
            report = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            global_report = report["progress"]["global_mvp_release"]
            self.assertEqual("UNKNOWN", global_report["status"])
            self.assertIsNone(global_report["percent"])
            self.assertTrue(global_report["missing_task_refs"])

    def test_global_progress_requires_exact_task_revision(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            bundle = accepted_bundle(root, commit, plan(root, [task()]))
            bundle["global_scope"] = global_scope(root, task_refs=[{"sprint_id": "S005", "task_id": "TASK-ONE", "revision": 2}])
            report = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            global_report = report["progress"]["global_mvp_release"]
            self.assertEqual("UNKNOWN", global_report["status"])
            self.assertEqual(2, global_report["missing_task_refs"][0]["revision"])

    def test_global_progress_rejects_duplicate_task_contribution(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            bundle = accepted_bundle(root, commit, plan(root, [task()]))
            bundle["global_scope"] = global_scope(root, units=[
                {"id": "MVP-UNIT-ONE", "effort_weight": 1, "task_refs": [{"sprint_id": "S005", "task_id": "TASK-ONE", "revision": 1}]},
                {"id": "MVP-UNIT-TWO", "effort_weight": 1, "task_refs": [{"sprint_id": "S005", "task_id": "TASK-ONE", "revision": 1}]},
            ])
            report = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("INVALID", report["progress"]["global_mvp_release"]["status"])
            self.assertIn("more than once", report["progress"]["global_mvp_release"]["reason"])

    def test_global_progress_requires_current_approval_declaration(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            bundle = accepted_bundle(root, commit, plan(root, [task()]))
            reference = global_scope_approval(root, expires_at="2026-11-01T00:00:00Z")
            bundle["global_scope"] = global_scope(root, approval_reference=reference)
            report = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            global_report = report["progress"]["global_mvp_release"]
            self.assertEqual("BLOCKED", global_report["status"])
            self.assertEqual("BLOCKED", global_report["approval"]["status"])
            self.assertFalse(global_report["authorization_granted"])

    def test_resource_record_preserves_unknown_host_and_consumption_without_execution_authority(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, _ = prepared_root(Path(temporary) / "repo")
            plan_path = root / "README.md"
            record = {
                "schema_version": "1.0.0", "id": "RUN-S005-UNKNOWN", "revision": 1,
                "project_id": local_project_id(root), "sprint_id": "S005", "task_id": "TASK-S005-08",
                "plan_reference": {"path": "README.md", "sha256": hashlib.sha256(plan_path.read_bytes()).hexdigest()},
                "mode": "unknown", "requested_model": None, "observed_model": None,
                "requested_effort": None, "observed_effort": None, "host_capability_status": "unknown",
                "iterations": 1, "retries": 0, "max_iterations": 1, "max_retries": 2,
                "consumption_status": "unknown", "budget_usd": 0, "budget_approval_reference": None,
                "stop_condition": "Stop before any additional spend or unverified external operation.",
                "context_references": [], "checkpoint_reference": None, "handoff_reference": None,
                "recorded_at": "2026-11-27T00:00:00Z", "actor": "Synthetic fixture",
            }
            report = validate_resource_record(root, record)
            self.assertEqual("NEEDS_REVIEW", report["status"])
            self.assertFalse(report["execution_authorized"])
            self.assertTrue(any("host capability" in error for error in report["errors"]))
            self.assertTrue(any("consumption" in error for error in report["errors"]))

    def test_resource_record_rejects_excess_retries_and_positive_budget_without_approval(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, _ = prepared_root(Path(temporary) / "repo")
            plan_path = root / "README.md"
            record = {
                "schema_version": "1.0.0", "id": "RUN-S005-EXCESS", "revision": 1,
                "project_id": local_project_id(root), "sprint_id": "S005", "task_id": "TASK-S005-08",
                "plan_reference": {"path": "README.md", "sha256": hashlib.sha256(plan_path.read_bytes()).hexdigest()},
                "mode": "metered", "requested_model": "model-x", "observed_model": "model-x",
                "requested_effort": "medium", "observed_effort": "medium", "host_capability_status": "verified",
                "iterations": 3, "retries": 3, "max_iterations": 3, "max_retries": 2,
                "consumption_status": "known", "budget_usd": 1, "budget_approval_reference": None,
                "stop_condition": "Stop when the approved budget ceiling is reached.",
                "context_references": [], "checkpoint_reference": None, "handoff_reference": None,
                "recorded_at": "2026-11-27T00:00:00Z", "actor": "Synthetic fixture",
            }
            report = validate_resource_record(root, record)
            self.assertEqual("BLOCKED", report["status"])
            self.assertFalse(report["execution_authorized"])
            self.assertTrue(any("maximum of two" in error for error in report["errors"]))
            self.assertTrue(any("approval evidence" in error for error in report["errors"]))

    def test_fixture_b_inconsistent_sprint_blocks_acceptance_and_close(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            cycle = plan(root, [task("TASK-ONE", 50, ["TASK-TWO"]), task("TASK-TWO", 50, ["TASK-ONE"])])
            malicious = event(commit, event_id="EVT-SELF-ACCEPT", old="proposed", new="accepted", role="implementer")
            malicious["actor"]["identity"] = malicious["recorded_by"]["identity"]
            bundle = accepted_bundle(root, commit, cycle, [malicious])
            bundle["evidence"] = []
            bundle["reviews"][0]["evidence_refs"] = [{"id": "EVD-MISSING", "revision": 1}]
            trace = audit_traceability(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("BLOCKED", trace["status"])
            self.assertTrue(any(issue["code"] == "DEPENDENCY_CYCLE" for issue in trace["issues"]))
            self.assertTrue(any(issue["code"] == "CRITERION_EVIDENCE_MISSING" for issue in trace["issues"]))
            self.assertTrue(any(issue["code"] == "TASK_TRANSITION_EVIDENCE" for issue in trace["issues"]), trace["issues"])

    def test_fixture_c_scope_revision_adds_task_with_approval_and_preserves_cancellation_weight(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, _ = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task(weight=100)])
            (root / ".specforge/records/approvals/scope.json").write_text(json.dumps({
                "schema_version": "1.0.0", "approval_id": "scope-r2", "declared_by": {"actor": "Owner", "role": "product_owner"},
                "action": "sprint.scope.revise", "scope": ["project:specforge", "sprint:S005", "scope:SCOPE-r2"], "destination": "synthetic-local-repository",
                "budget": {"currency": "USD", "amount": 0}, "source_reference": "approval.md", "valid_from": "2026-01-01T00:00:00Z",
                "authenticity": "not_verified", "effective_permission": "not_verified",
            }), encoding="utf-8")
            revision = {"schema_version": "1.0.0", "revision_id": "SCOPE-r2", "sprint_id": "S005", "base_plan_revision": 1, "previous_revision": "SCOPE-r1", "approval_reference": ".specforge/records/approvals/scope.json", "reason": "Add independently scoped synthetic task", "created_at": "2026-11-27T00:00:00Z", "changes": [
                {"task_id": "TASK-ONE", "action": "reweight", "previous_weight": 100, "new_weight": 60, "rationale": "Redistribute approved effort"},
                {"task_id": "TASK-TWO", "action": "add", "previous_weight": None, "new_weight": 40, "new_task": task("TASK-TWO", 40), "rationale": "Add approved work"},
            ]}
            report = validate_scope_revision(root, sprint, revision, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("VALID", report["status"], report)
            self.assertEqual({"TASK-ONE": "60", "TASK-TWO": "40"}, report["weights"])
            self.assertEqual("TASK-TWO", report["added_tasks"][0]["id"])
            cancellation = {"schema_version": "1.0.0", "revision_id": "SCOPE-r2", "sprint_id": "S005", "base_plan_revision": 1, "previous_revision": "SCOPE-r1", "approval_reference": ".specforge/records/approvals/scope.json", "reason": "Cancel without deleting historical effort", "created_at": "2026-11-27T00:00:00Z", "changes": [{"task_id": "TASK-ONE", "action": "cancel", "previous_weight": 100, "new_weight": None, "rationale": "Owner-approved cancellation"}]}
            canceled = validate_scope_revision(root, sprint, cancellation, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("VALID", canceled["status"], canceled)
            self.assertTrue(canceled["denominator_retained"])
            self.assertEqual(["TASK-ONE"], canceled["cancelled_task_ids"])

    def test_fixture_c_scope_change_recalculates_progress_without_dropping_cancelled_effort(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task(weight=100)])
            events = [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-REVIEW", old="in_progress", new="review", role="implementer", sequence=3),
                event(commit, event_id="EVT-ACCEPT", old="review", new="accepted", role="architect", sequence=4),
            ]
            for item in events:
                if item["event_id"] in {"EVT-START", "EVT-REVIEW", "EVT-ACCEPT"}:
                    item["approval_reference"] = None
                if item["event_id"] in {"EVT-START", "EVT-REVIEW"}:
                    item["actor"]["identity"] = "Implementer"
            bundle = accepted_bundle(root, commit, sprint, events)
            initial = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("100.00", initial["progress"]["accepted"]["percent"])
            (root / ".specforge/records/approvals/scope.json").write_text(json.dumps({
                "schema_version": "1.0.0", "approval_id": "scope-r2", "declared_by": {"actor": "Owner", "role": "product_owner"},
                "action": "sprint.scope.revise", "scope": ["project:specforge", "sprint:S005", "scope:SCOPE-r2"],
                "destination": "synthetic-local-repository", "source_reference": "approval.md", "valid_from": "2026-01-01T00:00:00Z",
                "authenticity": "not_verified", "effective_permission": "not_verified",
            }), encoding="utf-8")
            added = {"schema_version": "1.0.0", "revision_id": "SCOPE-r2", "sprint_id": "S005", "base_plan_revision": 1, "previous_revision": "SCOPE-r1",
                "approval_reference": ".specforge/records/approvals/scope.json", "reason": "Add a not-yet-complete task to the approved denominator",
                "created_at": "2026-11-27T00:00:00Z", "changes": [
                    {"task_id": "TASK-ONE", "action": "reweight", "previous_weight": 100, "new_weight": 60, "rationale": "Redistribute effort"},
                    {"task_id": "TASK-TWO", "action": "add", "previous_weight": None, "new_weight": 40, "new_task": task("TASK-TWO", 40), "rationale": "Add approved effort"},
                ]}
            RecordStore(root).save("scope_revisions", added)
            omitted_revision = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("BLOCKED", omitted_revision["status"], "a caller cannot omit a persisted approved scope revision")
            after_add = calculate_progress(root, bundle, scope_revisions=[added], as_of="2026-11-27T12:00:00Z")
            self.assertEqual("60.00", after_add["progress"]["accepted"]["percent"], after_add)
            self.assertEqual(Decimal("100"), Decimal(after_add["scope"]["denominator"]))
            (root / ".specforge/records/approvals/scope-r3.json").write_text(json.dumps({
                "schema_version": "1.0.0", "approval_id": "scope-r3", "declared_by": {"actor": "Owner", "role": "product_owner"},
                "action": "sprint.scope.revise", "scope": ["project:specforge", "sprint:S005", "scope:SCOPE-r3"],
                "destination": "synthetic-local-repository", "source_reference": "approval.md", "valid_from": "2026-01-01T00:00:00Z",
                "authenticity": "not_verified", "effective_permission": "not_verified",
            }), encoding="utf-8")
            canceled = {"schema_version": "1.0.0", "revision_id": "SCOPE-r3", "sprint_id": "S005", "base_plan_revision": 1, "previous_revision": "SCOPE-r2",
                "approval_reference": ".specforge/records/approvals/scope-r3.json", "reason": "Cancel the added task while preserving its historical denominator",
                "created_at": "2026-11-27T00:01:00Z", "changes": [
                    {"task_id": "TASK-TWO", "action": "cancel", "previous_weight": 40, "new_weight": None, "rationale": "Retain canceled effort"},
                ]}
            RecordStore(root).save("scope_revisions", canceled)
            after_cancel = calculate_progress(root, bundle, scope_revisions=[added, canceled], as_of="2026-11-27T12:00:00Z")
            self.assertEqual("60.00", after_cancel["progress"]["accepted"]["percent"])
            self.assertEqual(Decimal("100"), Decimal(after_cancel["scope"]["denominator"]))
            self.assertEqual(Decimal("40"), Decimal(after_cancel["scope"]["canceled_weight_retained"]))

    def test_scope_revision_rejects_expired_approval(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, _ = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            expired = {"schema_version": "1.0.0", "approval_id": "expired-scope", "declared_by": {"actor": "Owner", "role": "product_owner"}, "action": "sprint.scope.revise", "scope": ["project:specforge", "sprint:S005", "scope:SCOPE-r2"], "destination": "synthetic-local-repository", "source_reference": "approval.md", "valid_from": "2026-01-01T00:00:00Z", "expires_at": "2026-11-01T00:00:00Z", "authenticity": "not_verified", "effective_permission": "not_verified"}
            (root / ".specforge/records/approvals/expired.json").write_text(json.dumps(expired), encoding="utf-8")
            revision = {"schema_version": "1.0.0", "revision_id": "SCOPE-r2", "sprint_id": "S005", "base_plan_revision": 1, "previous_revision": "SCOPE-r1", "approval_reference": ".specforge/records/approvals/expired.json", "reason": "Test expiry", "created_at": "2026-11-27T00:00:00Z", "changes": [{"task_id": "TASK-ONE", "action": "reweight", "previous_weight": 100, "new_weight": 100, "rationale": "No-op scope fixture"}]}
            report = validate_scope_revision(root, sprint, revision, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("BLOCKED", report["status"])

    def test_fixture_c_evidence_remains_valid_after_unrelated_commit_and_stales_after_linked_change(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            events = [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-REVIEW", old="in_progress", new="review", role="implementer", sequence=3),
                event(commit, event_id="EVT-ACCEPT", old="review", new="accepted", role="architect", sequence=4),
            ]
            events[1]["approval_reference"] = events[2]["approval_reference"] = events[3]["approval_reference"] = None
            events[1]["actor"]["identity"] = events[2]["actor"]["identity"] = "Implementer"
            bundle = accepted_bundle(root, commit, sprint, events)
            initial_progress = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("100.00", initial_progress["progress"]["accepted"]["percent"])
            first = validate_evidence_record(root, bundle["evidence"][0], acceptance_catalog=bundle["acceptance_catalog"], as_of="2026-11-27T12:00:00Z")
            self.assertEqual("VALID", first["status"])
            (root / "unrelated.txt").write_text("unrelated", encoding="utf-8")
            commit_all(root, "test: unrelated commit")
            still_valid = validate_evidence_record(root, bundle["evidence"][0], acceptance_catalog=bundle["acceptance_catalog"], as_of="2026-11-27T12:00:00Z")
            self.assertEqual("VALID", still_valid["status"])
            unrelated_progress = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("100.00", unrelated_progress["progress"]["accepted"]["percent"])
            (root / "README.md").write_text("changed linked artifact\n", encoding="utf-8")
            commit_all(root, "test: relevant artifact change")
            stale = validate_evidence_record(root, bundle["evidence"][0], acceptance_catalog=bundle["acceptance_catalog"], as_of="2026-11-27T12:00:00Z")
            self.assertEqual("STALE", stale["status"])
            changed_progress = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertIn("progress", changed_progress, {"status": changed_progress.get("status"), "traceability_status": changed_progress.get("traceability_status"), "issues": (changed_progress.get("traceability") or {}).get("issues"), "history": (changed_progress.get("traceability") or {}).get("transition_report")})
            self.assertEqual("0.00", changed_progress["progress"]["accepted"]["percent"], changed_progress)

    def test_malformed_nested_trace_input_returns_structured_invalid_report(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, _ = prepared_root(Path(temporary) / "repo")
            report = audit_traceability(root, {"schema_version": "1.0.0", "project": {"id": "specforge", "repository_identity": GitInspector(root).inspect().repository_identity}, "spec_records": []})
            self.assertEqual("INVALID", report["status"])
            self.assertIsInstance(report["errors"], list)

    def test_fixture_a_successful_sprint_g3_is_ready_without_close_authority(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            events = sprint_lifecycle(commit) + [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-REVIEW", old="in_progress", new="review", role="implementer", sequence=3),
                event(commit, event_id="EVT-ACCEPT", old="review", new="accepted", role="architect", sequence=4),
            ]
            for item in events:
                if item["event_id"] in {"EVT-START", "EVT-REVIEW", "EVT-ACCEPT"}:
                    item["approval_reference"] = None
                if item["event_id"] in {"EVT-START", "EVT-REVIEW"}:
                    item["actor"]["identity"] = "Implementer"
            bundle = accepted_bundle(root, commit, sprint, events)
            _, handoff_id = persist_test_context(root)
            bundle["context"] = {"handoff_id": handoff_id}
            report = evaluate_readiness(root, "G3", evaluation_bundle=bundle, stage="pre_close", as_of="2026-11-27T12:00:00Z")
            self.assertEqual("READY", report["status"], report)
            self.assertFalse(report["close_authorized"])
            final = evaluate_readiness(root, "G3", evaluation_bundle=bundle, stage="final_close", as_of="2026-11-27T12:00:00Z")
            self.assertEqual("READY", final["status"], final)
            self.assertFalse(final["merge_authorized"])

    def test_g3_final_close_rejects_valid_handoff_from_noncurrent_checkpoint(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            events = sprint_lifecycle(commit) + [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-REVIEW", old="in_progress", new="review", role="implementer", sequence=3),
                event(commit, event_id="EVT-ACCEPT", old="review", new="accepted", role="architect", sequence=4),
            ]
            for item in events:
                if item["event_id"] in {"EVT-START", "EVT-REVIEW", "EVT-ACCEPT"}:
                    item["approval_reference"] = None
                if item["event_id"] in {"EVT-START", "EVT-REVIEW"}:
                    item["actor"]["identity"] = "Implementer"
            bundle = accepted_bundle(root, commit, sprint, events)
            _, old_handoff_id = persist_test_context(root)
            bundle["context"] = {"handoff_id": old_handoff_id}

            current = prepare_checkpoint(checkpoint_seed(), GitInspector(root).inspect())
            ContextStore(root).save_checkpoint(current)
            commit_all(root, "test: advance the current checkpoint pointer")
            # The old handoff remains intrinsically valid, but no longer covers
            # the checkpoint currently selected by current.json.
            self.assertEqual(old_handoff_id, ContextStore(root).read_handoff(old_handoff_id)["handoff_id"])
            report = evaluate_readiness(root, "G3", evaluation_bundle=bundle, stage="final_close", as_of="2026-11-27T12:00:00Z")
            handoff_check = next(check for check in report["checks"] if check["id"] == "G3-HANDOFF")
            self.assertEqual("FAIL", handoff_check["status"], handoff_check)
            self.assertIn("does not reference the checkpoint", handoff_check["reason"])
            self.assertFalse(report["close_authorized"])
            self.assertFalse(report["merge_authorized"])

    def test_g3_post_integration_evidence_can_be_committed_after_integrated_commit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = init_repo(Path(temporary) / "repo")
            project = {
                "id": local_project_id(root),
                "repository_identity": GitInspector(root).inspect().repository_identity,
            }
            (root / "integrated-work.txt").write_text("squash-integrated work\n", encoding="utf-8")
            integrated_commit = commit_all(root, "test: synthetic squash integration")

            evidence_path = "docs/operations/post-integration.json"
            target = root / evidence_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps({
                "project": project,
                "sprint_id": "S005",
                "policy": "squash_merge",
                "integrated_commit": integrated_commit,
            }, sort_keys=True) + "\n", encoding="utf-8")
            evidence_commit = commit_all(root, "test: record post-integration evidence")
            reference = {
                "path": evidence_path,
                "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                # The report is recorded after integration and therefore has a
                # later source commit than the commit it attests to.
                "source_commit": evidence_commit,
            }
            sprint_plan = plan(root, [task()])
            sprint_plan["integration_policy"] = "squash_merge"
            bundle = {
                "project": project,
                "sprint_plan": sprint_plan,
                "integration": {
                    "status": "verified",
                    "commit": integrated_commit,
                    "evidence_reference": reference,
                },
            }

            report = evaluate_readiness(
                root, "G3", evaluation_bundle=bundle, stage="final_close",
                as_of="2026-11-27T12:00:00Z",
            )
            self.assertIn("checks", report, report)
            integration_check = next(check for check in report["checks"] if check["id"] == "G3-POST-INTEGRATION")
            self.assertEqual("PASS", integration_check["status"], integration_check)
            self.assertFalse(report["close_authorized"])
            self.assertFalse(report["merge_authorized"])

    def test_synthetic_squash_fixture_preserves_history_and_requires_new_context(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, _ = prepared_root(Path(temporary) / "repo")
            git(root, "switch", "-c", "feature/synthetic")
            (root / "feature.txt").write_text("feature-only artifact\n", encoding="utf-8")
            git(root, "add", "feature.txt")
            git(root, "commit", "-m", "test: feature-only work before evidence")
            feature_only_commit = GitInspector(root).inspect().commit
            sprint = plan(root, [task()])
            events = [
                event(feature_only_commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(feature_only_commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(feature_only_commit, event_id="EVT-REVIEW", old="in_progress", new="review", role="implementer", sequence=3),
                event(feature_only_commit, event_id="EVT-ACCEPT", old="review", new="accepted", role="architect", sequence=4),
            ]
            events[1]["approval_reference"] = events[2]["approval_reference"] = events[3]["approval_reference"] = None
            events[1]["actor"]["identity"] = events[2]["actor"]["identity"] = "Implementer"
            bundle = accepted_bundle(root, feature_only_commit, sprint, events)
            proof_hash = hashlib.sha256((root / "feature.txt").read_bytes()).hexdigest()
            bundle["evidence"][0]["artifacts"] = [{"path": "feature.txt", "purpose": "feature-exclusive synthetic proof", "sha256": proof_hash, "source_commit": feature_only_commit}]
            store = RecordStore(root)
            store.save("evidence", bundle["evidence"][0])
            store.save("reviews", bundle["reviews"][0])
            for transition in events:
                store.save("transitions", transition, evaluation_bundle=bundle)
            commit_all(root, "test: persist synthetic feature evidence and reviews")
            before_squash = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertIn("progress", before_squash, before_squash)
            self.assertEqual("100.00", before_squash["progress"]["accepted"]["percent"], before_squash)
            old_checkpoint_id, old_handoff_id = persist_test_context(root)
            self.assertEqual("READY", restore_context(root)["status"])
            self.assertEqual("READY", audit_context(root)["status"])
            self.assertEqual(old_handoff_id, ContextStore(root).read_handoff(old_handoff_id)["handoff_id"])
            checkpoint_path = root / ".specforge/context/checkpoints" / f"{old_checkpoint_id}.json"
            handoff_path = root / ".specforge/context/handoffs" / f"{old_handoff_id}.json"
            evidence_path = root / ".specforge/records/evidence/EVD-ONE-r1.json"
            review_path = root / ".specforge/records/reviews/REV-ONE-r1.json"
            transition_paths = [root / ".specforge/records/transitions" / f"{item['event_id']}.json" for item in events]
            historical_hashes = {checkpoint_path.name: hashlib.sha256(checkpoint_path.read_bytes()).hexdigest(), handoff_path.name: hashlib.sha256(handoff_path.read_bytes()).hexdigest(), evidence_path.name: hashlib.sha256(evidence_path.read_bytes()).hexdigest(), review_path.name: hashlib.sha256(review_path.read_bytes()).hexdigest(), **{path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in transition_paths}}

            git(root, "switch", "main")
            git(root, "merge", "--squash", "feature/synthetic")
            git(root, "commit", "-m", "test: squash synthetic feature")
            main_commit = GitInspector(root).inspect().commit
            self.assertFalse(GitInspector(root).is_ancestor(feature_only_commit, main_commit))
            stale = audit_context(root, old_checkpoint_id)
            self.assertEqual("STALE", stale["status"])
            self.assertIn("COMMIT_NOT_ANCESTOR", {item["code"] for item in stale["issues"]})
            self.assertEqual(historical_hashes[checkpoint_path.name], hashlib.sha256(checkpoint_path.read_bytes()).hexdigest())
            self.assertEqual(historical_hashes[handoff_path.name], hashlib.sha256(handoff_path.read_bytes()).hexdigest())
            after_squash = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertIn("progress", after_squash, {"status": after_squash.get("status"), "traceability_status": after_squash.get("traceability_status"), "issues": (after_squash.get("traceability") or {}).get("issues"), "history": (after_squash.get("traceability") or {}).get("transition_report")})
            self.assertEqual("0.00", after_squash["progress"]["accepted"]["percent"], after_squash)
            self.assertNotEqual("READY", after_squash["traceability_status"])

            new_main_commit = GitInspector(root).inspect().commit
            refreshed_evidence = json.loads(json.dumps(bundle["evidence"][0]))
            refreshed_evidence["revision"] = 2
            refreshed_evidence["source_commit"] = new_main_commit
            refreshed_evidence["recorded_at"] = "2026-11-27T00:01:00Z"
            refreshed_evidence["artifacts"] = [{"path": "feature.txt", "purpose": "revalidated feature artifact after squash", "sha256": proof_hash, "source_commit": new_main_commit}]
            refreshed_review = json.loads(json.dumps(bundle["reviews"][0]))
            refreshed_review["revision"] = 2
            refreshed_review["source_commit"] = new_main_commit
            refreshed_review["reviewed_at"] = "2026-11-27T00:02:00Z"
            refreshed_review["evidence_refs"] = [{"id": "EVD-ONE", "revision": 2}]
            store.save("evidence", refreshed_evidence)
            store.save("reviews", refreshed_review)
            bundle["evidence"].append(refreshed_evidence)
            bundle["reviews"].append(refreshed_review)
            revalidate_review = event(new_main_commit, event_id="EVT-REVALIDATE", old="stale", new="review", role="implementer", sequence=5)
            revalidate_review["project"] = bundle["project"]
            revalidate_review["actor"]["identity"] = "Implementer"
            revalidate_review["evidence_refs"] = [{"id": "EVD-ONE", "revision": 2}]
            reaccept = event(new_main_commit, event_id="EVT-REACCEPT", old="review", new="accepted", role="architect", sequence=6)
            reaccept["evidence_refs"] = [{"id": "EVD-ONE", "revision": 2}, {"id": "REV-ONE", "revision": 2}]
            reaccept["project"] = bundle["project"]
            reaccept["actor"]["identity"] = "Synthetic reviewer"
            revalidate_review["recorded_by"] = {"identity": "Implementer", "role": "implementer"}
            store.save("transitions", revalidate_review, evaluation_bundle=bundle)
            store.save("transitions", reaccept, evaluation_bundle=bundle)
            bundle["transition_events"].extend([revalidate_review, reaccept])
            commit_all(root, "test: persist post-squash evidence revalidation")
            after_revalidation = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("100.00", after_revalidation["progress"]["accepted"]["percent"], after_revalidation)
            self.assertEqual("READY", after_revalidation["traceability_status"])
            for path in (evidence_path, review_path, *transition_paths):
                self.assertEqual(historical_hashes[path.name], hashlib.sha256(path.read_bytes()).hexdigest())

            new_checkpoint = prepare_checkpoint(checkpoint_seed(), GitInspector(root).inspect())
            ContextStore(root).save_checkpoint(new_checkpoint)
            new_handoff, _ = create_handoff({
                "expires_at": None, "source_checkpoint": {"checkpoint_id": new_checkpoint["checkpoint_id"]},
                "sender": {"role": "implementer", "logical_id": "synthetic-sender"}, "recipient": {"role": "reviewer", "logical_id": "synthetic-recipient"},
                "task": "Revalidate synthetic context after squash", "authorized_scope": ["Persist a validated local checkpoint", "Review the checkpoint"],
                "completed": ["squash ancestry check"], "pending": ["independent review"], "evidence": [], "blockers": [],
                "constraints": ["No external operations"], "allowed_operations": [], "next_action": "Review the revalidated context.",
            }, root)
            commit_all(root, "test: persist post-squash context")
            self.assertEqual("READY", restore_context(root)["status"])
            self.assertEqual("READY", audit_context(root)["status"])
            self.assertEqual(new_handoff["handoff_id"], ContextStore(root).read_handoff(new_handoff["handoff_id"])["handoff_id"])

    def test_preview_rejection_cannot_become_favorable_state_during_replay(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            RecordStore(root).save("sprints", sprint)
            rejected = event(commit, event_id="EVT-REPLAY-REJECTED", new="accepted", role="architect")
            rejected["project"] = sprint["project"]
            preview = preview_transition(root, sprint, rejected, [])
            replay = derive_states(sprint, [rejected], root=root, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("INVALID", preview["status"])
            self.assertEqual("proposed", replay["states"]["task:TASK-ONE"])
            self.assertEqual("BLOCKED", replay["status"])

    def test_reviewer_cannot_self_certify_by_rewriting_the_implementer_field(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            events = [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-REVIEW", old="in_progress", new="review", role="implementer", sequence=3),
                event(commit, event_id="EVT-ACCEPT", old="review", new="accepted", role="architect", sequence=4),
            ]
            events[1]["approval_reference"] = events[2]["approval_reference"] = events[3]["approval_reference"] = None
            events[1]["actor"]["identity"] = events[2]["actor"]["identity"] = "Implementer"
            bundle = accepted_bundle(root, commit, sprint, events)
            bundle["reviews"][0]["implementer"] = {"identity": "Synthetic reviewer", "role": "architect"}
            report = audit_traceability(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertNotEqual("VALID", report["review_results"][0]["status"])
            self.assertEqual([], report["accepted_evidence_matrix"])

    def test_evidence_linked_to_wrong_test_criterion_cannot_verify_or_accept(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            events = [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-REVIEW", old="in_progress", new="review", role="implementer", sequence=3),
                event(commit, event_id="EVT-ACCEPT", old="review", new="accepted", role="architect", sequence=4),
            ]
            events[1]["approval_reference"] = events[2]["approval_reference"] = events[3]["approval_reference"] = None
            events[1]["actor"]["identity"] = events[2]["actor"]["identity"] = "Implementer"
            bundle = accepted_bundle(root, commit, sprint, events)
            bundle["test_definitions"][0]["criterion_refs"] = [{"id": "AC-OTHER", "revision": 1}]
            report = audit_traceability(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("BLOCKED", report["evidence"][0]["status"])
            self.assertEqual([], report["accepted_evidence_matrix"])

    def test_started_and_blocked_tasks_do_not_count_as_implemented(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task()])
            events = [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-BLOCK", old="in_progress", new="blocked", role="implementer", sequence=3),
            ]
            events[1]["approval_reference"] = None
            events[1]["actor"]["identity"] = "Implementer"
            events[2]["approval_reference"] = None
            bundle = accepted_bundle(root, commit, sprint, events)
            report = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("0.00", report["progress"]["implementation"]["percent"])
            self.assertEqual("0.00", report["progress"]["verified"]["percent"])
            self.assertEqual("0.00", report["progress"]["accepted"]["percent"])

    def test_g3_checks_required_zero_weight_task_even_if_displayed_progress_is_100(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            sprint = plan(root, [task("TASK-ONE", 100), task("TASK-ZERO", 0)])
            events = sprint_lifecycle(commit) + [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-REVIEW", old="in_progress", new="review", role="implementer", sequence=3),
                event(commit, event_id="EVT-ACCEPT", old="review", new="accepted", role="architect", sequence=4),
            ]
            for item in events:
                if item.get("entity_type") == "task" and item["event_id"] in {"EVT-START", "EVT-REVIEW", "EVT-ACCEPT"}:
                    item["approval_reference"] = None
                if item.get("entity_type") == "task" and item["event_id"] in {"EVT-START", "EVT-REVIEW"}:
                    item["actor"]["identity"] = "Implementer"
            bundle = accepted_bundle(root, commit, sprint, events)
            _, handoff_id = persist_test_context(root)
            bundle["context"] = {"handoff_id": handoff_id}
            progress = calculate_progress(root, bundle, as_of="2026-11-27T12:00:00Z")
            self.assertEqual("100.00", progress["progress"]["accepted"]["percent"])
            report = evaluate_readiness(root, "G3", evaluation_bundle=bundle, stage="pre_close", as_of="2026-11-27T12:00:00Z")
            acceptance = next(item for item in report["checks"] if item["id"] == "G3-INDEPENDENT-ACCEPTANCE")
            self.assertEqual("FAIL", acceptance["status"])
            self.assertFalse(report["close_authorized"])

    def test_global_progress_uses_two_independent_accepted_sprint_records(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, commit = prepared_root(Path(temporary) / "repo")
            approval_path = root / ".specforge/records/approvals/sprint-006.json"
            approval_path.write_text(json.dumps({
                "schema_version": "1.0.0", "approval_id": "synthetic-s006", "declared_by": {"actor": "Owner", "role": "product_owner"},
                "action": "sprint.approve", "scope": [f"project:{local_project_id(root)}", "sprint:S006"],
                "destination": "synthetic-local-repository", "budget": {"currency": "USD", "amount": 0},
                "source_reference": "approval.md", "valid_from": "2026-01-01T00:00:00Z",
                "authenticity": "not_verified", "effective_permission": "not_verified",
            }), encoding="utf-8")
            commit = commit_all(root, "test: record second synthetic sprint approval")
            first_plan = plan(root, [task()])
            first_events = [
                event(commit, event_id="EVT-READY", old="proposed", new="ready", role="product_owner", sequence=1),
                event(commit, event_id="EVT-START", old="ready", new="in_progress", role="implementer", sequence=2),
                event(commit, event_id="EVT-REVIEW", old="in_progress", new="review", role="implementer", sequence=3),
                event(commit, event_id="EVT-ACCEPT", old="review", new="accepted", role="architect", sequence=4),
            ]
            for item in first_events:
                if item["event_id"] in {"EVT-START", "EVT-REVIEW", "EVT-ACCEPT"}:
                    item["approval_reference"] = None
                if item["event_id"] in {"EVT-START", "EVT-REVIEW"}:
                    item["actor"]["identity"] = "Implementer"
            first_bundle = accepted_bundle(root, commit, first_plan, first_events)
            second_plan = json.loads(json.dumps(first_plan))
            second_plan["sprint"] = {"id": "S006", "revision": 1, "title": "Independent synthetic sprint"}
            second_plan["approval_reference"] = ".specforge/records/approvals/sprint-006.json"
            second_events = json.loads(json.dumps(first_events))
            for item in second_events:
                item["event_id"] = item["event_id"] + "-S006"
                item["sprint_id"] = "S006"
                if item["event_id"].startswith("EVT-READY"):
                    item["approval_reference"] = ".specforge/records/approvals/sprint-006.json"
            second_bundle = accepted_bundle(root, commit, second_plan, second_events)
            first_bundle["sprint_evaluations"] = [second_bundle]
            first_bundle["global_scope"] = global_scope(root, units=[
                {"id": "GLOBAL-ONE", "effort_weight": 2, "task_refs": [{"sprint_id": "S005", "task_id": "TASK-ONE", "revision": 1}]},
                {"id": "GLOBAL-TWO", "effort_weight": 3, "task_refs": [{"sprint_id": "S006", "task_id": "TASK-ONE", "revision": 1}]},
            ])
            report = calculate_progress(root, first_bundle, as_of="2026-11-27T12:00:00Z")
            global_report = report["progress"]["global_mvp_release"]
            self.assertEqual("CALCULATED", global_report["status"], global_report)
            self.assertEqual("100.00", global_report["percent"])
            self.assertEqual("5", global_report["denominator"])

    def test_resource_record_cannot_raise_canonical_ai_plan_limits(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, _ = prepared_root(Path(temporary) / "repo")
            plan_data = json.loads((ROOT / "tests/fixtures/sprint-004/ai-bounded-plan.json").read_text(encoding="utf-8"))
            plan_data["task"]["id"] = "TASK-ONE"
            plan_dir = root / ".specforge/plans"
            plan_dir.mkdir(parents=True)
            plan_path = plan_dir / "ai-plan.json"
            plan_path.write_text(json.dumps(plan_data), encoding="utf-8")
            sprint = plan(root, [task()])
            sprint["tasks"][0]["resource_plan_refs"] = [".specforge/plans/ai-plan.json"]
            data = {
                "schema_version": "1.0.0", "id": "RUN-LIMIT-RAISE", "revision": 1,
                "project_id": local_project_id(root), "sprint_id": "S005", "task_id": "TASK-ONE",
                "plan_reference": {"path": ".specforge/plans/ai-plan.json", "sha256": hashlib.sha256(plan_path.read_bytes()).hexdigest()},
                "mode": "included", "requested_model": None, "observed_model": None,
                "requested_effort": "medium", "observed_effort": None, "host_capability_status": "unknown",
                "iterations": 1, "retries": 0, "max_iterations": 5, "max_retries": 1,
                "consumption_status": "unknown", "budget_usd": 0, "stop_condition": "Stop at the canonical plan limit.",
                "context_references": [], "checkpoint_reference": None, "handoff_reference": None,
                "recorded_at": "2026-11-27T00:00:00Z", "actor": "Synthetic fixture",
            }
            report = validate_resource_record(root, data, project_id=local_project_id(root), sprint_plan=sprint, task=sprint["tasks"][0])
            self.assertEqual("BLOCKED", report["status"])
            self.assertTrue(any("raises iteration or retry limits" in error for error in report["errors"]))
            self.assertFalse(report["execution_authorized"])

    def test_resource_record_rejects_foreign_task_missing_plan_insufficient_budget_and_reached_limit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root, _ = prepared_root(Path(temporary) / "repo")
            plan_fixture = json.loads((ROOT / "tests/fixtures/sprint-004/ai-bounded-plan.json").read_text(encoding="utf-8"))

            def plan_file(name: str, *, task_id: str, maximum_iterations: int = 4, budget: str = "0") -> tuple[str, dict]:
                value = json.loads(json.dumps(plan_fixture))
                value["plan_id"] = name
                value["task"]["id"] = task_id
                value["limits"]["maximum_iterations"] = maximum_iterations
                value["consumption"]["additional_budget_usd"] = budget
                relative = f".specforge/plans/{name}.json"
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(value), encoding="utf-8")
                return relative, value

            def resource_record(identifier: str, relative: str, *, iterations: int = 1, budget_usd: float | None = 0) -> dict:
                target = root / relative
                return {
                    "schema_version": "1.0.0", "id": identifier, "revision": 1,
                    "project_id": local_project_id(root), "sprint_id": "S005", "task_id": "TASK-ONE",
                    "plan_reference": {"path": relative, "sha256": hashlib.sha256(target.read_bytes()).hexdigest()},
                    "mode": "included", "requested_model": None, "observed_model": None,
                    "requested_effort": "medium", "observed_effort": None, "host_capability_status": "unknown",
                    "iterations": iterations, "retries": 0, "max_iterations": iterations, "max_retries": 1,
                    "consumption_status": "unknown", "budget_usd": budget_usd, "budget_approval_reference": None,
                    "stop_condition": "Stop at the canonical plan limit or budget.",
                    "context_references": [], "checkpoint_reference": None, "handoff_reference": None,
                    "recorded_at": "2026-11-27T00:00:00Z", "actor": "Synthetic fixture",
                }

            sprint = plan(root, [task()])
            foreign_path, _ = plan_file("foreign-task", task_id="TASK-OTHER")
            sprint["tasks"][0]["resource_plan_refs"] = [foreign_path]
            foreign = validate_resource_record(
                root, resource_record("RUN-FOREIGN", foreign_path),
                project_id=local_project_id(root), sprint_plan=sprint, task=sprint["tasks"][0],
            )
            self.assertEqual("BLOCKED", foreign["status"])
            self.assertTrue(any("targets a different task" in item for item in foreign["errors"]))

            missing_reference = ".specforge/plans/missing-required-plan.json"
            sprint["tasks"][0]["resource_plan_refs"] = [missing_reference]
            missing = validate_resource_record(
                root, resource_record("RUN-MISSING", "README.md"),
                project_id=local_project_id(root), sprint_plan=sprint, task=sprint["tasks"][0],
            )
            self.assertEqual("BLOCKED", missing["status"])
            self.assertTrue(any("not linked from the exact task revision" in item for item in missing["errors"]))

            insufficient_path, _ = plan_file("zero-budget", task_id="TASK-ONE", budget="0")
            sprint["tasks"][0]["resource_plan_refs"] = [insufficient_path]
            insufficient = validate_resource_record(
                root, resource_record("RUN-OVER-BUDGET", insufficient_path, budget_usd=0.01),
                project_id=local_project_id(root), sprint_plan=sprint, task=sprint["tasks"][0],
            )
            self.assertEqual("BLOCKED", insufficient["status"])
            self.assertTrue(any("exceeds the canonical AI plan budget" in item for item in insufficient["errors"]))

            reached_path, _ = plan_file("one-iteration", task_id="TASK-ONE", maximum_iterations=1)
            sprint["tasks"][0]["resource_plan_refs"] = [reached_path]
            reached = validate_resource_record(
                root, resource_record("RUN-REACHED", reached_path, iterations=1),
                project_id=local_project_id(root), sprint_plan=sprint, task=sprint["tasks"][0],
            )
            self.assertEqual("REACHED", reached["limit_state"])
            self.assertNotEqual("VALID", reached["status"])


if __name__ == "__main__":
    unittest.main()
