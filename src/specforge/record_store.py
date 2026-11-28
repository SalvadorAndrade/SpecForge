"""Confined immutable JSON record storage for Spec Engine entities."""

from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any

from specforge.contracts import packaged_schema, validate
from specforge.context.common import ContextError, canonical_json, ensure_directory, safe_repo_path, write_immutable
from specforge.context.store import local_project_id
from specforge.git.inspector import GitInspectionError, GitInspector


_KINDS = {
    "specifications": ("specifications", "requirements-specifications.schema.json", ("record_revision",)),
    "acceptance": ("acceptance", "acceptance-catalog.schema.json", ("catalog_revision",)),
    "sprints": ("sprints", "sprint-plan.schema.json", ("sprint", "revision")),
    "scope_revisions": ("scope-revisions", "scope-revision.schema.json", ("revision_id",)),
    "transitions": ("transitions", "transition-event.schema.json", ("event_id",)),
    "evidence": ("evidence", "evidence-record.schema.json", ("id", "revision")),
    "reviews": ("reviews", "review-record.schema.json", ("id", "revision")),
    "tests": ("tests", "validation-definition.schema.json", ("id", "revision")),
    "resources": ("resources", "resource-execution-record.schema.json", ("id", "revision")),
    "global_scopes": ("global-scopes", "global-scope.schema.json", ("scope_id", "revision")),
}
_SAFE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$")


def _identity(kind: str, record: Any) -> str:
    if kind not in _KINDS or not isinstance(record, dict):
        raise ContextError("unknown record kind or record must be one JSON object")
    if kind == "sprints":
        sprint = record.get("sprint")
        key = f"{sprint.get('id')}-r{sprint.get('revision')}" if isinstance(sprint, dict) else ""
    elif kind in {"evidence", "reviews", "tests", "resources"}:
        identifier = record.get("id", "")
        revision = record.get("revision", "")
        key = f"{identifier}-r{revision}"
    elif kind == "specifications":
        key = f"specifications-r{record.get('record_revision', '')}"
    elif kind == "acceptance":
        key = f"acceptance-r{record.get('catalog_revision', '')}"
    elif kind == "global_scopes":
        key = f"{record.get('scope_id', '')}-r{record.get('revision', '')}"
    elif kind == "scope_revisions":
        key = record.get("revision_id", "")
    else:
        key = record.get("event_id", "")
    if not _SAFE.fullmatch(key):
        raise ContextError("record has no stable, safe identity/revision for immutable storage")
    return key


class RecordStore:
    """Stores canonical records below `.specforge/records/` without overwrites."""

    def __init__(self, root: Path):
        self.root = root.resolve(strict=True)

    def path_for(self, kind: str, record: Any) -> Path:
        if kind not in _KINDS:
            raise ContextError("unknown record kind")
        directory, _, _ = _KINDS[kind]
        relative = f".specforge/records/{directory}/{_identity(kind, record)}.json"
        return safe_repo_path(self.root, relative, allow_final_missing=True)

    def save(self, kind: str, record: Any, *, evaluation_bundle: dict[str, Any] | None = None) -> Path:
        """Validate and append one record. Existing revisions are immutable."""
        if kind not in _KINDS:
            raise ContextError("unknown record kind")
        directory, _, _ = _KINDS[kind]
        errors = self.validate(kind, record)
        if errors:
            raise ContextError(f"{kind} record does not satisfy its canonical schema: " + "; ".join(errors[:5]))
        if kind == "transitions":
            # Transition writes must pass the same preview/replay rules as the
            # CLI path. Review and acceptance transitions additionally need the
            # complete current bundle; a bare event is never enough.
            if not isinstance(evaluation_bundle, dict) or not isinstance(record.get("sprint_id"), str):
                raise ContextError("transition writes require a sprint identity and complete evaluation bundle")
            plan_id = f"{record['sprint_id']}-r{record['plan_revision']}"
            plan = self.read("sprints", plan_id)
            events = self.list("transitions")
            from specforge.sprint_engine import preview_transition
            bundle = {**evaluation_bundle, "sprint_plan": plan, "transition_events": events}
            report = preview_transition(self.root, plan, record, events, apply=True, evaluation_bundle=bundle)
            if report.get("status") != "APPLIED_LOCAL":
                details = [item.get("code", "transition_precondition_failed") if isinstance(item, dict) else str(item) for item in report.get("errors", [])]
                history_issues = (report.get("history") or {}).get("issues", [])
                trace_issues = (report.get("traceability") or {}).get("issues", [])
                detail = [item.get("code", "unknown") for item in [*history_issues, *trace_issues] if isinstance(item, dict)]
                raise ContextError("transition failed shared semantic preconditions: " + "; ".join([*details, *detail]))
            return self.path_for(kind, record)
        identity = _identity(kind, record)
        path = ensure_directory(self.root, f".specforge/records/{directory}") / f"{identity}.json"
        write_immutable(path, canonical_json(record))
        return path

    def validate(self, kind: str, record: Any) -> list[str]:
        if kind not in _KINDS:
            return ["unknown record kind"]
        errors = validate(packaged_schema(_KINDS[kind][1]), record)
        if errors or not isinstance(record, dict):
            return errors
        try:
            snapshot = GitInspector(self.root).inspect()
        except (GitInspectionError, OSError):
            return ["repository identity could not be verified"]
        project = record.get("project")
        if isinstance(project, dict) and (project.get("id") != local_project_id(self.root) or project.get("repository_identity") != snapshot.repository_identity):
            errors.append("record project/repository identity differs from the local repository")
        if record.get("project_id") is not None and record["project_id"] != local_project_id(self.root):
            errors.append("record project ID differs from the local repository")
        source_commit = record.get("source_commit")
        if source_commit is not None and not GitInspector(self.root).commit_exists(source_commit):
            errors.append("record source commit does not exist in the local repository")
        return errors

    def read(self, kind: str, identifier: str) -> dict[str, Any]:
        if kind not in _KINDS or not _SAFE.fullmatch(identifier):
            raise ContextError("unknown record kind or unsafe record identifier")
        directory, schema_name, _ = _KINDS[kind]
        path = safe_repo_path(self.root, f".specforge/records/{directory}/{identifier}.json", must_exist=True)
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ContextError("stored record is unreadable valid JSON") from exc
        errors = validate(packaged_schema(schema_name), value)
        if errors or _identity(kind, value) != identifier:
            raise ContextError("stored record fails its canonical schema or filename identity")
        return value

    def list(self, kind: str) -> list[dict[str, Any]]:
        if kind not in _KINDS:
            raise ContextError("unknown record kind")
        directory, _, _ = _KINDS[kind]
        target = safe_repo_path(self.root, f".specforge/records/{directory}", allow_final_missing=True)
        if not target.exists():
            return []
        records = []
        for path in sorted(target.glob("*.json")):
            stem = path.stem
            records.append(self.read(kind, stem))
        return records
