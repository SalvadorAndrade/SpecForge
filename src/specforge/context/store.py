"""Validated, immutable checkpoint and handoff persistence."""

from __future__ import annotations

from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import tomllib
from typing import Any

from specforge.context.common import (
    ContextError, StoreLock, canonical_json, require_valid, safe_repo_path,
    format_checker, is_link, sha256_bytes, storage_paths, utc_now, write_atomic, write_immutable,
)
from specforge.git.inspector import GitInspector, GitSnapshot


class PartialPersistenceError(ContextError):
    """History exists but the pointer or rendered view did not update."""


class UnverifiedLegacyHandoffError(ContextError):
    """A readable handoff predates content-integrity verification."""


def handoff_schema_name(record: dict[str, Any]) -> str:
    version = record.get("schema_version")
    if version == "1.0":
        return "context-handoff.schema.json"
    if version == "1.1":
        return "context-handoff-v1.1.schema.json"
    raise ContextError(f"unsupported handoff schema version: {version}")


def handoff_content_digest(record: dict[str, Any]) -> str:
    """Hash canonical handoff content without its detached integrity field."""
    unsigned = {key: value for key, value in record.items() if key != "integrity"}
    return sha256_bytes(canonical_json(unsigned))


def add_handoff_integrity(record: dict[str, Any]) -> dict[str, Any]:
    sealed = dict(record)
    sealed["integrity"] = {"algorithm": "sha256", "digest": handoff_content_digest(sealed)}
    return sealed


def verify_handoff_integrity(record: dict[str, Any]) -> str:
    """Return verified for v1.1; identify v1.0 as legacy and unverifiable."""
    if record.get("schema_version") == "1.0":
        return "legacy_unverified"
    expected = handoff_content_digest(record)
    integrity = record.get("integrity")
    if not isinstance(integrity, dict) or integrity.get("algorithm") != "sha256" or integrity.get("digest") != expected:
        raise ContextError("handoff content integrity digest does not match")
    return "verified"


def _json_file(path: Path) -> tuple[dict[str, Any], bytes]:
    try:
        raw = path.read_bytes()
        value = json.loads(raw)
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ContextError(f"invalid or unreadable JSON artifact: {path.name}") from exc
    if not isinstance(value, dict):
        raise ContextError(f"JSON artifact must contain an object: {path.name}")
    return value, raw


def capture_references(root: Path, documents: list[dict[str, str]]) -> list[dict[str, str]]:
    references: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in documents:
        path = item.get("path", "")
        if path in seen:
            raise ContextError(f"duplicate referenced document: {path}")
        seen.add(path)
        target = safe_repo_path(root, path, must_exist=True)
        if not target.is_file():
            raise ContextError(f"referenced document is not a file: {path}")
        purpose = item.get("purpose", "reference")
        references.append({"path": path, "sha256": hashlib.sha256(target.read_bytes()).hexdigest(), "purpose": purpose})
    return references


def verify_checkpoint_references(root: Path, record: dict[str, Any]) -> list[str]:
    """Return linked paths whose current content is missing or has changed."""
    problems: list[str] = []
    for ref in record["references"]:
        try:
            target = safe_repo_path(root, ref["path"], must_exist=True)
        except ContextError:
            problems.append(ref["path"])
            continue
        if sha256_bytes(target.read_bytes()) != ref["sha256"]:
            problems.append(ref["path"])
    return problems


def local_project_id(root: Path, fallback: str = "specforge") -> str:
    pyproject = root / "pyproject.toml"
    if is_link(pyproject):
        raise ContextError("pyproject.toml cannot be a symlink")
    if not pyproject.exists():
        return fallback
    try:
        value = tomllib.loads(safe_repo_path(root, "pyproject.toml", must_exist=True).read_text(encoding="utf-8"))
        name = value.get("project", {}).get("name")
    except (OSError, tomllib.TOMLDecodeError):
        return fallback
    if isinstance(name, str) and re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", name):
        return name
    return fallback


def prepare_checkpoint(seed: dict[str, Any], snapshot: GitSnapshot) -> dict[str, Any]:
    """Add generated identity, time and observed Git metadata to user context."""
    import uuid

    reserved = {"schema_version", "checkpoint_id", "created_at", "project", "git", "persistence"}
    if reserved.intersection(seed):
        raise ContextError("checkpoint seed cannot override generated identity or observed Git fields")
    references: list[dict[str, str]] = []
    for item in seed.get("references", []):
        if not isinstance(item, dict) or set(item) - {"path", "purpose", "sha256"} or "path" not in item:
            raise ContextError("checkpoint references must contain only path, purpose and optional sha256")
        refs = capture_references(snapshot.root, [{"path": item["path"], "purpose": item.get("purpose", "reference")}])
        if item.get("sha256") and item["sha256"] != refs[0]["sha256"]:
            raise ContextError(f"referenced document hash changed: {item['path']}")
        references.append(refs[0])
    # This snapshot is taken before this operation writes its own checkpoint,
    # pointer or rendered view. Therefore every reported change predates this
    # operation and must remain visible, including local context-store edits.
    dirty_paths = sorted({path for change in snapshot.changes for path in (change.path, change.original_path) if path})
    return {
        **{**seed, "references": references},
        "schema_version": "1.0",
        "checkpoint_id": "chk-" + uuid.uuid4().hex[:12],
        "created_at": utc_now(),
        "project": {"id": local_project_id(snapshot.root), "repository_identity": snapshot.repository_identity},
        "git": {
            "branch": snapshot.branch,
            "context_commit": snapshot.commit,
            "detached": snapshot.detached,
            "working_tree": "dirty" if dirty_paths else "clean",
            "unpersisted_paths": dirty_paths,
        },
        "persistence": {"state": "local", "revision": 1},
    }


def render_checkpoint(record: dict[str, Any]) -> str:
    """Render a readable view from the canonical structured checkpoint."""
    project, git, sprint = record["project"], record["git"], record["sprint"]
    branch = git["branch"] or "(detached HEAD)"
    lines = [
        f"# Checkpoint — {sprint['id']} context persisted",
        "",
        "This file is generated from the structured checkpoint; JSON is authoritative.",
        "",
        "## Identity and Git",
        "",
        f"- Checkpoint: `{record['checkpoint_id']}` (schema {record['schema_version']}).",
        f"- Created (UTC): `{record['created_at']}`.",
        f"- Project: `{project['id']}`; repository: `{project['repository_identity']}`.",
        f"- Branch: `{branch}`; context commit: `{git['context_commit']}`.",
        f"- Working tree at capture: `{git['working_tree']}`.",
        "- Commit containing this checkpoint is derived from Git after the artifact is committed; it is not embedded here.",
        f"- Persistence: `{record['persistence']['state']}`; local revision `{record['persistence']['revision']}`.",
        "",
        "## Session and goal",
        "",
        f"- Session: `{record['session']['session_id']}`; role: `{record['session']['actor_role']}`.",
        f"- Sprint/task: `{sprint['id']}` / `{sprint['task_id'] or 'unspecified'}`.",
        f"- Objective: {record['objective']}",
        "",
        "## Authorized scope and references",
        "",
    ]
    lines.extend(f"- {item}" for item in record["authorized_scope"])
    lines.append(f"- Decisions: {', '.join(record['decision_refs']) or '(none recorded)'}.")
    lines.append(f"- Acceptance: {', '.join(record['acceptance_refs']) or '(none recorded)'}.")
    lines.extend(["", "## Evidence", ""])
    if record["evidence"]:
        lines.extend(f"- [{e['result']}/{e['kind']}] {e['summary']}" + (f" (`{e['path']}`)" if e["path"] else "") for e in record["evidence"])
    else:
        lines.append("- No evidence recorded.")
    lines.extend(["", "## Changes and unpersisted information", ""])
    if record["changes"]:
        lines.extend(f"- `{change['path']}` — {change['summary']}" for change in record["changes"])
    else:
        lines.append("- No change summary recorded.")
    if git["unpersisted_paths"]:
        lines.append("- At capture, unpersisted paths: " + ", ".join(f"`{path}`" for path in git["unpersisted_paths"]) + ".")
    if record["non_persisted_information"]:
        lines.extend(f"- Not persisted: {item}" for item in record["non_persisted_information"])
    lines.extend(["", "## Blockers and pending work", ""])
    if record["blockers"]:
        lines.extend(f"- {b['id']} — {b['summary']} (owner: {b['owner']}; recovery: {b['recovery']})" for b in record["blockers"])
    else:
        lines.append("- No active implementation blockers recorded.")
    if record["pending"]:
        lines.extend(f"- {p['summary']} (owner: {p['owner']}; phase: {p['phase']})" for p in record["pending"])
    lines.extend(["", "## Constraints", ""])
    lines.extend(f"- {item}" for item in record["constraints"])
    lines.extend(["", "## Next action", "", record["next_action"], "", "## Integrity and recovery", "", "- Verify `current.json`, the checkpoint digest and Git references with `specforge restore` or `specforge context-audit`.", "- Restore is read-only; it does not roll back code. Dirty work is not recoverable from this checkpoint.", "- Linked evidence is stale only when its referenced content changes; unrelated commits do not invalidate it.", ""])
    return "\n".join(lines)


class ContextStore:
    def __init__(self, root: Path):
        self.root = root.resolve(strict=True)
        self.paths = storage_paths(self.root, create=False)

    def _checkpoint_path(self, checkpoint_id: str) -> Path:
        if not re.fullmatch(r"chk-[a-f0-9]{12}", checkpoint_id):
            raise ContextError("invalid checkpoint identifier")
        return safe_repo_path(self.root, f".specforge/context/checkpoints/{checkpoint_id}.json")

    def _handoff_path(self, handoff_id: str) -> Path:
        if not re.fullmatch(r"hof-[a-f0-9]{12}", handoff_id):
            raise ContextError("invalid handoff identifier")
        return safe_repo_path(self.root, f".specforge/context/handoffs/{handoff_id}.json")

    def _operation_path(self, checkpoint_id: str) -> Path:
        if not re.fullmatch(r"chk-[a-f0-9]{12}", checkpoint_id):
            raise ContextError("invalid checkpoint operation identifier")
        return safe_repo_path(self.root, f".specforge/context/operations/{checkpoint_id}.json")

    def list_persistence_operations(self) -> list[dict[str, Any]]:
        directory = self.paths["operations"]
        if is_link(directory):
            raise ContextError("persistence operations directory is a symlink")
        if not directory.exists():
            return []
        if not directory.is_dir():
            raise ContextError("persistence operations path is not a directory")
        records: list[dict[str, Any]] = []
        required = {"schema_version", "kind", "checkpoint_id", "phase", "started_at", "previous_pointer_sha256"}
        for path in sorted(directory.glob("chk-*.json")):
            if is_link(path) or not path.is_file():
                raise ContextError(f"persistence operation record is unsafe: {path.name}")
            record, _ = _json_file(path)
            if set(record) != required or record.get("schema_version") != "1.0" or record.get("kind") != "checkpoint_save":
                raise ContextError(f"persistence operation record has invalid fields: {path.name}")
            checkpoint_id = record.get("checkpoint_id")
            if checkpoint_id != path.stem or not re.fullmatch(r"chk-[a-f0-9]{12}", str(checkpoint_id)):
                raise ContextError(f"persistence operation identifier does not match its filename: {path.name}")
            if record.get("phase") not in {"started", "history_written", "pointer_written"}:
                raise ContextError(f"persistence operation phase is invalid: {path.name}")
            if not isinstance(record.get("started_at"), str):
                raise ContextError(f"persistence operation timestamp is invalid: {path.name}")
            previous_digest = record.get("previous_pointer_sha256")
            if previous_digest is not None and not re.fullmatch(r"[a-f0-9]{64}", str(previous_digest)):
                raise ContextError(f"persistence operation pointer digest is invalid: {path.name}")
            records.append(record)
        return records

    def read_pointer(self) -> tuple[dict[str, Any], bytes] | None:
        path = self.paths["current"]
        if is_link(path):
            raise ContextError("current pointer is a symlink")
        if not path.exists():
            return None
        pointer, raw = _json_file(path)
        required = {"schema_version", "checkpoint_id", "checkpoint_sha256", "updated_at"}
        if set(pointer) != required or pointer.get("schema_version") != "1.0":
            raise ContextError("current pointer has invalid fields or schema version")
        if not re.fullmatch(r"chk-[a-f0-9]{12}", str(pointer.get("checkpoint_id", ""))):
            raise ContextError("current pointer has invalid checkpoint identifier")
        if not re.fullmatch(r"[a-f0-9]{64}", str(pointer.get("checkpoint_sha256", ""))):
            raise ContextError("current pointer has invalid checkpoint digest")
        if not isinstance(pointer.get("updated_at"), str):
            raise ContextError("current pointer has invalid timestamp")
        try:
            format_checker().check(pointer["updated_at"], "date-time")
        except Exception as exc:
            raise ContextError("current pointer timestamp is invalid") from exc
        return pointer, raw

    def read_checkpoint(self, checkpoint_id: str) -> tuple[dict[str, Any], bytes]:
        path = self._checkpoint_path(checkpoint_id)
        if is_link(path) or not path.is_file():
            raise ContextError(f"checkpoint artifact is absent or unsafe: {checkpoint_id}")
        record, raw = _json_file(path)
        if record.get("checkpoint_id") != checkpoint_id:
            raise ContextError("checkpoint filename and internal ID differ")
        require_valid("context-checkpoint.schema.json", record)
        self._semantic_checkpoint_checks(record)
        return record, raw

    def _semantic_checkpoint_checks(self, record: dict[str, Any]) -> None:
        seen: set[str] = set()
        for ref in record["references"]:
            path = ref["path"]
            safe_repo_path(self.root, path)
            if path in seen:
                raise ContextError(f"duplicate reference path: {path}")
            seen.add(path)
        for item in record["git"]["unpersisted_paths"]:
            safe_repo_path(self.root, item)
        for change in record["changes"]:
            safe_repo_path(self.root, change["path"])
        for item in record["evidence"]:
            if item["path"] is not None:
                safe_repo_path(self.root, item["path"])

    def load_current(self) -> tuple[dict[str, Any], dict[str, Any], bytes, bytes] | None:
        pointer_pair = self.read_pointer()
        if pointer_pair is None:
            return None
        pointer, pointer_raw = pointer_pair
        record, checkpoint_raw = self.read_checkpoint(pointer["checkpoint_id"])
        if sha256_bytes(checkpoint_raw) != pointer["checkpoint_sha256"]:
            raise ContextError("current pointer digest does not match checkpoint content")
        return pointer, record, pointer_raw, checkpoint_raw

    def save_checkpoint(self, record: dict[str, Any]) -> dict[str, Any]:
        require_valid("context-checkpoint.schema.json", record)
        self._semantic_checkpoint_checks(record)
        inspector = GitInspector(self.root)
        snapshot = inspector.inspect()
        if record["project"]["repository_identity"] != snapshot.repository_identity:
            raise ContextError("checkpoint repository identity does not match this repository")
        if record["project"]["id"] != local_project_id(self.root):
            raise ContextError("checkpoint project ID does not match this repository")
        if record["git"]["branch"] != snapshot.branch or record["git"]["detached"] != snapshot.detached or record["git"]["context_commit"] != snapshot.commit:
            raise ContextError("checkpoint Git observation no longer matches the current branch and commit")
        if not inspector.commit_exists(record["git"]["context_commit"]):
            raise ContextError("checkpoint context commit does not exist locally")
        changed_refs = verify_checkpoint_references(self.root, record)
        if changed_refs:
            raise ContextError("referenced document changed before persistence: " + ", ".join(changed_refs))
        paths = storage_paths(self.root, create=True)
        history = safe_repo_path(self.root, f".specforge/context/checkpoints/{record['checkpoint_id']}.json")
        if history.exists() or is_link(history):
            raise ContextError(f"checkpoint ID collision: {record['checkpoint_id']}")
        operation_path = self._operation_path(record["checkpoint_id"])
        if operation_path.exists() or is_link(operation_path):
            raise ContextError(f"checkpoint persistence operation already exists: {record['checkpoint_id']}")
        pointer_path = paths["current"]
        if is_link(pointer_path) or (pointer_path.exists() and not pointer_path.is_file()):
            raise ContextError("current pointer path is not a regular file")
        before = pointer_path.read_bytes() if pointer_path.is_file() and not is_link(pointer_path) else None
        payload = canonical_json(record)
        pointer = {
            "schema_version": "1.0",
            "checkpoint_id": record["checkpoint_id"],
            "checkpoint_sha256": sha256_bytes(payload),
            "updated_at": utc_now(),
        }
        pointer_bytes = canonical_json(pointer)
        operation = {
            "schema_version": "1.0",
            "kind": "checkpoint_save",
            "checkpoint_id": record["checkpoint_id"],
            "phase": "started",
            "started_at": utc_now(),
            "previous_pointer_sha256": sha256_bytes(before) if before is not None else None,
        }
        with StoreLock(paths["lock"]):
            current = pointer_path.read_bytes() if pointer_path.is_file() and not is_link(pointer_path) else None
            if current != before:
                raise ContextError("current pointer changed concurrently; no checkpoint was written")
            write_atomic(operation_path, canonical_json(operation), mode=0o600)
            try:
                write_immutable(history, payload)
            except (OSError, ContextError):
                # The journal is retained: it records an interrupted operation
                # even when no history file was installed.
                raise
            operation["phase"] = "history_written"
            try:
                write_atomic(operation_path, canonical_json(operation), mode=0o600)
            except (OSError, ContextError) as exc:
                reason = str(exc) if isinstance(exc, ContextError) else exc.__class__.__name__
                raise PartialPersistenceError(f"checkpoint history saved at {history.relative_to(self.root)}; operation journal remains at {operation_path.relative_to(self.root)}: {reason}") from exc
            current_again = pointer_path.read_bytes() if pointer_path.is_file() and not is_link(pointer_path) else None
            if current_again != before:
                raise PartialPersistenceError(f"checkpoint history saved at {history.relative_to(self.root)} but current pointer changed concurrently; pointer was left untouched and operation journal remains at {operation_path.relative_to(self.root)}")
            try:
                write_atomic(pointer_path, pointer_bytes)
            except (OSError, ContextError) as exc:
                reason = str(exc) if isinstance(exc, ContextError) else exc.__class__.__name__
                raise PartialPersistenceError(f"checkpoint history saved at {history.relative_to(self.root)}; prior current pointer remains and operation journal is retained at {operation_path.relative_to(self.root)}: {reason}") from exc
            operation["phase"] = "pointer_written"
            try:
                write_atomic(operation_path, canonical_json(operation), mode=0o600)
            except (OSError, ContextError) as exc:
                reason = str(exc) if isinstance(exc, ContextError) else exc.__class__.__name__
                raise PartialPersistenceError(f"checkpoint and pointer saved, but operation journal remains at {operation_path.relative_to(self.root)}: {reason}") from exc
            try:
                write_atomic(paths["markdown"], render_checkpoint(record).encode("utf-8"), mode=0o644)
            except (OSError, ContextError) as exc:
                reason = str(exc) if isinstance(exc, ContextError) else exc.__class__.__name__
                raise PartialPersistenceError(f"checkpoint and pointer saved, but generated Markdown needs recovery; operation journal remains at {operation_path.relative_to(self.root)}: {reason}") from exc
            try:
                operation_path.unlink()
            except OSError as exc:
                raise PartialPersistenceError(f"checkpoint outputs are saved, but the operation journal remains at {operation_path.relative_to(self.root)}: {exc.__class__.__name__}") from exc
        return pointer

    def save_handoff(self, handoff: dict[str, Any]) -> Path:
        require_valid(handoff_schema_name(handoff), handoff)
        if verify_handoff_integrity(handoff) != "verified":
            raise ContextError("new handoffs require a verifiable content integrity digest")
        checkpoint_id = handoff["source_checkpoint"]["checkpoint_id"]
        record, raw = self.read_checkpoint(checkpoint_id)
        digest = sha256_bytes(raw)
        if digest != handoff["source_checkpoint"]["sha256"]:
            raise ContextError("handoff source checkpoint digest does not match")
        if handoff["project"] != record["project"]:
            raise ContextError("handoff project does not match source checkpoint")
        snapshot = GitInspector(self.root).inspect()
        if record["project"]["repository_identity"] != snapshot.repository_identity or record["project"]["id"] != local_project_id(self.root):
            raise ContextError("handoff source belongs to a different local project")
        if snapshot.branch != record["git"]["branch"] or snapshot.commit != record["git"]["context_commit"]:
            raise ContextError("current branch or HEAD differs from source checkpoint")
        if handoff["git"] != {"branch": record["git"]["branch"], "context_commit": record["git"]["context_commit"]}:
            raise ContextError("handoff Git reference does not match source checkpoint")
        self._validate_handoff_scope(handoff, record)
        stale_refs = verify_checkpoint_references(self.root, record)
        if stale_refs:
            raise ContextError("handoff source evidence is stale: " + ", ".join(stale_refs))
        _check_expiry(handoff.get("expires_at"))
        paths = storage_paths(self.root, create=True)
        target = safe_repo_path(self.root, f".specforge/context/handoffs/{handoff['handoff_id']}.json")
        with StoreLock(paths["lock"]):
            write_immutable(target, canonical_json(handoff))
        return target

    def read_handoff_artifact(self, handoff_id: str) -> tuple[dict[str, Any], bytes]:
        path = self._handoff_path(handoff_id)
        if is_link(path) or not path.is_file():
            raise ContextError(f"handoff artifact is absent or unsafe: {handoff_id}")
        handoff, raw = _json_file(path)
        if handoff.get("handoff_id") != handoff_id:
            raise ContextError("handoff filename and internal ID differ")
        require_valid(handoff_schema_name(handoff), handoff)
        return handoff, raw

    def read_handoff(self, handoff_id: str) -> dict[str, Any]:
        handoff, _ = self.read_handoff_artifact(handoff_id)
        integrity_status = verify_handoff_integrity(handoff)
        if integrity_status != "verified":
            raise UnverifiedLegacyHandoffError("legacy handoff schema 1.0 has no content integrity proof")
        source, raw = self.read_checkpoint(handoff["source_checkpoint"]["checkpoint_id"])
        if sha256_bytes(raw) != handoff["source_checkpoint"]["sha256"]:
            raise ContextError("handoff source checkpoint digest does not match")
        if handoff["project"] != source["project"]:
            raise ContextError("handoff project does not match source checkpoint")
        snapshot = GitInspector(self.root).inspect()
        if source["project"]["repository_identity"] != snapshot.repository_identity or source["project"]["id"] != local_project_id(self.root):
            raise ContextError("handoff source belongs to a different local project")
        if snapshot.branch != handoff["git"]["branch"]:
            raise ContextError("current branch differs from the handoff reference")
        verifier = GitInspector(self.root)
        if not verifier.commit_exists(handoff["git"]["context_commit"]):
            raise ContextError("handoff context commit is missing locally")
        relation = verifier.is_ancestor(handoff["git"]["context_commit"], snapshot.commit)
        if relation is not True:
            raise ContextError("current HEAD does not descend from the handoff context commit")
        if handoff["git"] != {"branch": source["git"]["branch"], "context_commit": source["git"]["context_commit"]}:
            raise ContextError("handoff Git reference does not match source checkpoint")
        self._validate_handoff_scope(handoff, source)
        stale_refs = verify_checkpoint_references(self.root, source)
        if stale_refs:
            raise ContextError("handoff source evidence is stale: " + ", ".join(stale_refs))
        _check_expiry(handoff.get("expires_at"))
        return handoff

    def _validate_handoff_scope(self, handoff: dict[str, Any], source: dict[str, Any]) -> None:
        source_scope = set(source["authorized_scope"])
        handoff_scope = set(handoff["authorized_scope"])
        if not handoff_scope.issubset(source_scope):
            raise ContextError("handoff scope exceeds the source checkpoint's recorded scope")
        referenced_paths = {ref["path"] for ref in source["references"]}
        for operation in handoff["allowed_operations"]:
            if operation["operation"] not in source_scope:
                raise ContextError("handoff operation is outside the source checkpoint's recorded scope")
            if operation["operation"] not in handoff_scope:
                raise ContextError("handoff operation is outside the handoff's authorized scope")
            _check_expiry(operation["valid_until"])
            approval_path = operation["authorization_ref"].split("#", 1)[0]
            if approval_path not in referenced_paths:
                raise ContextError("handoff authorization reference is not linked by the source checkpoint")
            safe_repo_path(self.root, approval_path, must_exist=True)

    def list_checkpoints(self) -> list[str]:
        directory = self.paths["checkpoints"]
        if is_link(directory):
            raise ContextError("checkpoint directory is a symlink")
        if not directory.exists():
            return []
        if not directory.is_dir():
            raise ContextError("checkpoint path is not a directory")
        return sorted(path.stem for path in directory.glob("chk-*.json") if path.is_file() and not is_link(path))

    def list_handoffs(self) -> list[str]:
        directory = self.paths["handoffs"]
        if is_link(directory):
            raise ContextError("handoff directory is a symlink")
        if not directory.exists():
            return []
        if not directory.is_dir():
            raise ContextError("handoff path is not a directory")
        return sorted(path.stem for path in directory.glob("hof-*.json") if path.is_file() and not is_link(path))


def _check_expiry(value: str | None) -> None:
    if value is None:
        return
    try:
        expires = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ContextError("handoff expiry is not a valid timestamp") from exc
    if expires.tzinfo is None:
        raise ContextError("handoff expiry must include timezone")
    if expires.timestamp() <= datetime.now().astimezone().timestamp():
        raise ContextError("handoff has expired")
