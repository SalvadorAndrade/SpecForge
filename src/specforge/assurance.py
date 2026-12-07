"""Canonical, non-caller-selectable assurance policy for Core approvals."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from specforge.contracts import packaged_schema, validate
from specforge.context.common import ContextError


POLICY_PATH = Path(__file__).resolve().parent / "policies" / "assurance-policy-v1.json"
# The schema validates shape; this independent pin prevents a caller or agent
# from changing the shipped policy file and having its new digest accepted as
# canonical at runtime. A policy revision requires a reviewed code change.
EXPECTED_POLICY_SHA256 = "2f59fe24563a0bec06b7d4a264c74a97a8fca8ad1333e4704be27b9dd60add60"


def load_assurance_policy() -> tuple[dict[str, Any], str]:
    """Load the policy shipped by SpecForge; callers cannot supply an override."""
    try:
        raw = POLICY_PATH.read_bytes()
        policy = json.loads(raw)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ContextError("canonical assurance policy is unavailable or invalid JSON") from exc
    errors = validate(packaged_schema("assurance-policy.schema.json"), policy)
    if errors or hashlib.sha256(raw).hexdigest() != EXPECTED_POLICY_SHA256:
        raise ContextError("canonical assurance policy failed its versioned contract")
    required_signatures = set(policy["signature_required_risk_levels"])
    if any(entry["risk_level"] in required_signatures for entry in policy["declarative_actions"].values()):
        raise ContextError("canonical assurance policy cannot declare an operation whose risk requires a signature")
    return policy, hashlib.sha256(raw).hexdigest()


def declaration_assurance(action: str, scope: Any) -> dict[str, Any]:
    """Report whether a v1 declaration explicitly opts into a permitted policy class."""
    policy, digest = load_assurance_policy()
    entry = policy["declarative_actions"].get(action)
    labels = set(scope) if isinstance(scope, list) and all(isinstance(item, str) for item in scope) else set()
    missing = sorted(set(entry["required_scope_labels"]) - labels) if entry else []
    signature_required = bool(entry and entry["risk_level"] in policy["signature_required_risk_levels"])
    if signature_required:
        missing.append("assurance:cryptographic-signature-required")
    eligible = bool(entry and not missing and not signature_required)
    return {
        "policy_id": policy["policy_id"],
        "policy_version": policy["schema_version"],
        "policy_sha256": digest,
        "authorization_basis": "DECLARATIVE",
        "declarative_scope_eligible": eligible,
        "declarative_assurance": entry["assurance"] if eligible else "NOT_APPLICABLE",
        "missing_scope_labels": missing,
        "readiness": "NOT_EVALUATED",
    }


def signed_assurance(*, verified: bool = False) -> dict[str, Any]:
    policy, digest = load_assurance_policy()
    return {
        "policy_id": policy["policy_id"],
        "policy_version": policy["schema_version"],
        "policy_sha256": digest,
        "authorization_basis": "VERIFIED_SIGNATURE" if verified else "NONE",
        "declarative_scope_eligible": False,
        "declarative_assurance": "NOT_APPLICABLE",
        "missing_scope_labels": [],
        "readiness": "NOT_EVALUATED",
    }


def development_attempt_eligibility(operation: str, branch: Any, *, draft: Any = None) -> tuple[bool, str]:
    """Bound external attempt eligibility to the canonical development-branch policy."""
    policy, _digest = load_assurance_policy()
    if operation not in policy["permission_attempt_operations"]:
        return False, "operation is outside the canonical development-attempt policy"
    if not isinstance(branch, str) or not branch or branch.casefold() in {"main", "master"}:
        return False, "a non-default development branch is required"
    if not any(branch.startswith(prefix) for prefix in policy["development_branch_prefixes"]):
        return False, "branch name is outside the canonical development-branch namespaces"
    if operation == "pull_request.create" and draft is not True:
        return False, "only an explicitly declared Draft PR may use consolidated development authorization"
    return True, "operation is explicitly limited to a named development branch"
