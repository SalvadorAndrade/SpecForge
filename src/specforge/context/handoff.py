"""Agent-neutral handoff creation and validation."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from specforge.context.common import ContextError, require_valid, sha256_bytes, utc_now
from specforge.context.store import (
    ContextStore, add_handoff_integrity, handoff_schema_name, local_project_id,
    verify_checkpoint_references,
)
from specforge.git.inspector import GitInspector


def prepare_handoff(seed: dict[str, Any], root: Path) -> dict[str, Any]:
    reserved = {"handoff_id", "created_at", "project", "git"}
    if reserved.intersection(seed):
        raise ContextError("handoff seed cannot override generated ID, time, project or Git fields")
    source = seed.get("source_checkpoint")
    if not isinstance(source, dict) or set(source) != {"checkpoint_id"}:
        raise ContextError("handoff seed must name exactly one source checkpoint ID")
    store = ContextStore(root)
    checkpoint, raw = store.read_checkpoint(source["checkpoint_id"])
    inspector = GitInspector(root)
    snapshot = inspector.inspect()
    if checkpoint["project"]["repository_identity"] != snapshot.repository_identity or checkpoint["project"]["id"] != local_project_id(snapshot.root):
        raise ContextError("source checkpoint belongs to a different repository")
    if checkpoint["git"]["branch"] != snapshot.branch:
        raise ContextError("current branch differs from the source checkpoint")
    if checkpoint["git"]["context_commit"] != snapshot.commit:
        raise ContextError("HEAD differs from source checkpoint context commit")
    stale_refs = verify_checkpoint_references(snapshot.root, checkpoint)
    if stale_refs:
        raise ContextError("source checkpoint has stale evidence: " + ", ".join(stale_refs))
    handoff = {
        **seed,
        "schema_version": "1.1",
        "handoff_id": "hof-" + uuid.uuid4().hex[:12],
        "created_at": utc_now(),
        "project": checkpoint["project"],
        "source_checkpoint": {"checkpoint_id": checkpoint["checkpoint_id"], "sha256": sha256_bytes(raw)},
        "git": {"branch": checkpoint["git"]["branch"], "context_commit": checkpoint["git"]["context_commit"]},
    }
    handoff = add_handoff_integrity(handoff)
    require_valid(handoff_schema_name(handoff), handoff)
    store._validate_handoff_scope(handoff, checkpoint)
    return handoff


def create_handoff(seed: dict[str, Any], root: Path) -> tuple[dict[str, Any], str]:
    handoff = prepare_handoff(seed, root)
    canonical_root = Path(root).resolve(strict=True)
    path = ContextStore(canonical_root).save_handoff(handoff)
    return handoff, path.relative_to(canonical_root).as_posix()
