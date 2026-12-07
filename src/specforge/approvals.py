"""Validation of declared approval evidence without identity or permission claims."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from specforge.contracts import packaged_schema, read_json, validate
from specforge.context.common import ContextError, safe_repo_path, valid_date_time
from specforge.assurance import declaration_assurance


def validate_approval(
    root: Path,
    reference: str,
    *,
    expected_action: str,
    project_id: str,
    required_role: str | None = None,
    required_scope: tuple[str, ...] = (),
    expected_destination: str | None = None,
    expected_budget_usd: float | None = None,
    expected_subject_digest: str | None = None,
    as_of: str | None = None,
    trust_policy_path: Path | None = None,
    request: dict[str, Any] | None = None,
) -> dict[str, Any]:
    try:
        approval_path = safe_repo_path(root, reference, must_exist=True)
        record = read_json(approval_path)
    except (ContextError, OSError) as exc:
        return {"status": "BLOCKED", "reference": reference, "reason": str(exc), "authenticity": "not_verified", "effective_permission": "not_verified"}
    if isinstance(record, dict) and record.get("schema_version") == "2.0.0":
        from specforge.approval_engine import verify_approval_v2
        from specforge.git.inspector import GitInspector
        try:
            repository_identity = GitInspector(root).inspect().repository_identity
        except (OSError, ValueError):
            repository_identity = None
        expected = {
            "schema_version": "1.0.0",
            "project_id": project_id,
            "repository_identity": repository_identity,
            "executor": None,
            "operation": expected_action,
            "target": expected_destination,
            "budget_usd": expected_budget_usd or 0,
            "required_role": required_role,
            "required_labels": list(required_scope),
        }
        if isinstance(request, dict):
            expected.update(request)
        # Readiness owns the decision's identity and required scope. A caller
        # request may supply the current executor/task context, but cannot
        # replace the canonical project, repository, action, target, budget,
        # role or required labels that the gate is evaluating.
        expected["project_id"] = project_id
        expected["repository_identity"] = repository_identity
        expected["schema_version"] = "1.0.0"
        expected["operation"] = expected_action
        if expected_destination is not None:
            expected["target"] = expected_destination
        if expected_budget_usd is not None:
            expected["budget_usd"] = expected_budget_usd
        if required_role is not None:
            expected["required_role"] = required_role
        expected["required_labels"] = list(required_scope)
        verified = verify_approval_v2(root, reference, trust_policy_path, expected, as_of=as_of)
        if expected_subject_digest and verified.get("scope_digest") != expected_subject_digest:
            verified.update(status="BLOCKED", reason="approval subject digest does not match the requested canonical subject", permission_granted=False)
        return verified
    errors = validate(packaged_schema("approval-evidence.schema.json"), record)
    if errors:
        return {"status": "BLOCKED", "reference": reference, "errors": ["approval record does not satisfy its schema"], "authenticity": "not_verified", "effective_permission": "not_verified"}
    try:
        safe_repo_path(root, record["source_reference"], must_exist=True)
    except ContextError as exc:
        return {"status": "BLOCKED", "reference": reference, "reason": "approval source evidence is incomplete: " + str(exc), "approval_id": record["approval_id"], "authenticity": "not_verified", "effective_permission": "not_verified"}
    if record["action"] != expected_action:
        return {"status": "BLOCKED", "reference": reference, "reason": "approval action does not match the requested subject", "approval_id": record["approval_id"], "authenticity": "not_verified", "effective_permission": "not_verified"}
    if expected_subject_digest is not None and record.get("subject_digest") != expected_subject_digest:
        return {"status": "BLOCKED", "reference": reference, "reason": "approval does not bind the exact canonical subject digest", "approval_id": record["approval_id"], "authenticity": "not_verified", "effective_permission": "not_verified"}
    required = {f"project:{project_id}", *required_scope}
    if not required.issubset(set(record["scope"])):
        return {"status": "BLOCKED", "reference": reference, "reason": "approval scope does not cover the project and subject", "approval_id": record["approval_id"], "authenticity": "not_verified", "effective_permission": "not_verified"}
    if required_role and record["declared_by"]["role"] != required_role:
        return {"status": "BLOCKED", "reference": reference, "reason": f"approval must declare role {required_role}", "approval_id": record["approval_id"], "authenticity": "not_verified", "effective_permission": "not_verified"}
    if expected_destination and record["destination"] != expected_destination:
        return {"status": "BLOCKED", "reference": reference, "reason": "approval destination does not match the requested target", "approval_id": record["approval_id"], "authenticity": "not_verified", "effective_permission": "not_verified"}
    if expected_budget_usd is not None:
        budget = record.get("budget")
        if not budget or budget["amount"] < expected_budget_usd:
            return {"status": "BLOCKED", "reference": reference, "reason": "approval budget does not cover the requested additional amount", "approval_id": record["approval_id"], "authenticity": "not_verified", "effective_permission": "not_verified"}
    timestamp = as_of or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    if not valid_date_time(timestamp):
        return {"status": "BLOCKED", "reference": reference, "reason": "as_of is not a valid RFC 3339 date-time", "approval_id": record["approval_id"], "authenticity": "not_verified", "effective_permission": "not_verified"}
    try:
        current = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        valid_from = datetime.fromisoformat(record["valid_from"].replace("Z", "+00:00"))
        expires = datetime.fromisoformat(record["expires_at"].replace("Z", "+00:00")) if record.get("expires_at") else None
        revoked = datetime.fromisoformat(record["revocation"]["revoked_at"].replace("Z", "+00:00")) if record.get("revocation") else None
    except (AttributeError, ValueError):
        return {"status": "BLOCKED", "reference": reference, "reason": "approval time evidence is invalid", "approval_id": record["approval_id"], "authenticity": "not_verified", "effective_permission": "not_verified"}
    if valid_from > current:
        state, reason = "BLOCKED", "approval is not yet valid"
    elif revoked and revoked <= current:
        state, reason = "BLOCKED", "approval has been revoked"
    elif expires and expires <= current:
        state, reason = "BLOCKED", "approval has expired"
    else:
        state, reason = "DECLARATION_VALID", None
    assurance = declaration_assurance(record["action"], record["scope"])
    return {
        "status": state,
        "reference": reference,
        "approval_id": record["approval_id"],
        "declared_role": record["declared_by"]["role"],
        "action": record["action"],
        "destination_verified": expected_destination is None or record["destination"] == expected_destination,
        "reason": reason,
        "authenticity": "not_verified",
        "effective_permission": "not_verified",
        "permission_granted": False,
        **assurance,
    }
