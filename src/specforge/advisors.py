"""Local deterministic advisor evaluation over explicit catalog candidates."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from importlib.resources import files
import hashlib
import json
import math
from typing import Any

from specforge.context.common import canonical_json
from specforge.contracts import packaged_schema, validate


CATALOG_VERSION = "1.0.0"
POLICY_VERSION = "1.0.0"
FEATURES = (
    "authentication", "authorization_rbac", "multi_tenancy", "billing", "ui",
    "email", "storage", "observability", "testing",
)
_CRITICAL_BY_KIND = {
    "stack": ("license", "security", "cost", "compatibility", "version", "maintenance", "dependencies"),
    "deployment": ("security", "cost", "compatibility", "maintenance"),
    "starter": ("license", "security", "cost", "compatibility", "version", "maintenance", "dependencies"),
    "architecture": ("license", "security", "cost", "compatibility", "version", "maintenance", "dependencies"),
}
_QUANT = Decimal("0.01")


def _canonical(value: Any) -> bytes:
    return canonical_json(value)


def _read_packaged_json(relative: str) -> tuple[Any, bytes]:
    raw = files("specforge").joinpath(relative).read_bytes()
    return json.loads(raw.decode("utf-8")), raw


def load_candidate_catalog() -> tuple[dict[str, Any], str]:
    """Read the single packaged candidate catalog and return its byte digest."""
    data, raw = _read_packaged_json("catalogs/advisor-candidates.v1.json")
    return data, hashlib.sha256(raw).hexdigest()


def _finite_numbers(value: Any, path: str = "$") -> list[str]:
    errors: list[str] = []
    if isinstance(value, float) and not math.isfinite(value):
        errors.append(f"{path}: numeric values must be finite")
    elif isinstance(value, dict):
        for key, item in value.items():
            errors.extend(_finite_numbers(item, f"{path}/{key}"))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            errors.extend(_finite_numbers(item, f"{path}/{index}"))
    return errors


def validate_candidate_catalog(catalog: Any) -> list[str]:
    errors = validate(packaged_schema("advisor-candidate-catalog.schema.json"), catalog)
    if errors:
        return errors
    assert isinstance(catalog, dict)
    evidence_by_id: dict[str, dict[str, Any]] = {}
    for evidence in catalog["evidence"]:
        if evidence["id"] in evidence_by_id:
            errors.append(f"duplicate catalog evidence id: {evidence['id']}")
        evidence_by_id[evidence["id"]] = evidence
        if evidence["state"] != "unknown" and (not evidence["source"] or not evidence["observed_on"]):
            errors.append(f"catalog evidence {evidence['id']} lacks source or observation date")
        if evidence["state"] == "unknown" and evidence["confidence"] is not None:
            errors.append(f"unknown catalog evidence {evidence['id']} cannot assert confidence")
    seen: set[str] = set()
    for candidate in catalog["candidates"]:
        identifier = candidate["id"]
        if identifier in seen:
            errors.append(f"duplicate candidate id: {identifier}")
        seen.add(identifier)
        if len(candidate["evidence_ids"]) != len(set(candidate["evidence_ids"])):
            errors.append(f"duplicate evidence reference in candidate {identifier}")
        for attribute in _CRITICAL_BY_KIND.get(candidate["kind"], ()):
            if attribute not in candidate["attributes"] or candidate["attributes"].get(attribute) is None:
                errors.append(f"candidate {identifier} must explicitly mark applicable {attribute} metadata as known, UNKNOWN or not applicable")
            value = candidate.get("attributes", {}).get(attribute)
            if value not in (None, "UNKNOWN", "not_applicable_for_external_starter"):
                bindings = [
                    evidence_by_id[evidence_id] for evidence_id in candidate.get("evidence_ids", [])
                    if evidence_id in evidence_by_id
                    and evidence_by_id[evidence_id].get("dimension") == attribute
                    and evidence_by_id[evidence_id].get("subject_id") == identifier
                    and evidence_by_id[evidence_id].get("supports") == [f"dimension:{attribute}"]
                    and evidence_by_id[evidence_id].get("state") == "verified"
                    and _normalized_evidence_value(evidence_by_id[evidence_id].get("value")) == _normalized_evidence_value(value)
                ]
                if not bindings:
                    errors.append(f"candidate {identifier} known {attribute} metadata must match scoped canonical evidence")
        for evidence_id in candidate["evidence_ids"]:
            if evidence_id not in evidence_by_id:
                errors.append(f"candidate {identifier} references absent evidence {evidence_id}")
        for feature, item in candidate["features"].items():
            for evidence_id in item["evidence_ids"]:
                if evidence_id not in evidence_by_id:
                    errors.append(f"candidate {identifier} feature {feature} references absent evidence {evidence_id}")
            if item["status"] != "unknown" and not item["evidence_ids"]:
                errors.append(f"candidate {identifier} feature {feature} asserts a status without evidence")
            if item["status"] == "unknown" and not any(
                evidence_id in evidence_by_id and evidence_by_id[evidence_id]["state"] == "unknown"
                for evidence_id in item["evidence_ids"]
            ):
                errors.append(f"candidate {identifier} feature {feature} must cite explicit unknown evidence")
        if candidate["kind"] == "starter" and set(candidate["features"]) != set(FEATURES):
            errors.append(f"starter candidate {identifier} must declare all feature statuses")
        for attribute, value in candidate["attributes"].items():
            if attribute in {"license", "security", "cost", "compatibility", "version", "maintenance", "dependencies"} and value not in (None, "UNKNOWN", "not_applicable_for_external_starter") and not _valid_dimension_value(attribute, value):
                errors.append(f"candidate {identifier} has an out-of-domain {attribute} value")
            if value == "UNKNOWN":
                matching = [evidence_by_id[eid] for eid in candidate["evidence_ids"] if eid in evidence_by_id and evidence_by_id[eid]["state"] == "unknown"]
                if attribute == "license":
                    matching = [item for item in matching if "license" in item["id"] or "license" in item["claim"].lower()]
                else:
                    matching = [item for item in matching if attribute.lower() in item["claim"].lower()]
                if not matching:
                    errors.append(f"candidate {identifier} marks {attribute} UNKNOWN without unknown provenance")
    return errors


def _unique(records: list[dict[str, Any]], key: str, label: str, errors: list[str]) -> set[str]:
    values = [item[key] for item in records]
    seen: set[str] = set()
    for value in values:
        if value in seen:
            errors.append(f"duplicate {label} identifier: {value}")
        seen.add(value)
    return seen


def _evidence_map(catalog: dict[str, Any], candidate: dict[str, Any], assessment: dict[str, Any]) -> dict[str, dict[str, Any]]:
    by_id = {item["id"]: item for item in catalog["evidence"]}
    selected = set(candidate.get("evidence_ids", []))
    for feature in candidate.get("features", {}).values():
        selected.update(feature.get("evidence_ids", []))
    result = {key: value for key, value in by_id.items() if key in selected}
    for item in assessment["evidence"]:
        if item["id"] in result:
            # A project evaluation cannot replace a fact in SpecForge's canonical catalog.
            result[item["id"]] = {"_duplicate": True}
        else:
            result[item["id"]] = item
    return result


_STATE_RANK = {"unknown": 0, "reported": 1, "estimated": 2, "verified": 3}
_NEGATIVE_VALUES = {"false", "no", "incompatible", "findings", "unsupported", "denied", "blocked", "absent", "invalid", "not_available", "not_licensed", "inactive", "archived", "not_assessed"}


def _is_negative(value: Any) -> bool:
    if value is False:
        return True
    if isinstance(value, str):
        return value.strip().lower().replace(" ", "_") in _NEGATIVE_VALUES
    if isinstance(value, dict):
        for key in ("satisfied", "compatible", "available", "secure", "licensed"):
            if value.get(key) is False:
                return True
        if isinstance(value.get("status"), str) and value["status"] in _NEGATIVE_VALUES:
            return True
    return False


def _valid_dimension_value(dimension: str, value: Any) -> bool:
    if dimension == "license":
        return isinstance(value, str) and bool(value.strip()) and value.strip().upper() not in {"UNKNOWN", "N/A", "UNSPECIFIED"}
    if dimension == "security":
        return isinstance(value, bool) or isinstance(value, str) and value in {"no_known_findings", "findings", "not_assessed"} or isinstance(value, dict) and isinstance(value.get("status"), str) and value["status"] in {"no_known_findings", "findings", "not_assessed"}
    if dimension == "compatibility":
        return isinstance(value, bool) or isinstance(value, str) and value in {"compatible", "incompatible", "partial"} or isinstance(value, dict) and isinstance(value.get("status"), str) and value["status"] in {"compatible", "incompatible", "partial"}
    if dimension == "cost":
        if isinstance(value, (int, float, Decimal)) and not isinstance(value, bool):
            return Decimal(str(value)) >= 0
        if isinstance(value, dict):
            amount, currency = value.get("amount"), value.get("currency")
            try:
                return amount is not None and Decimal(str(amount)) >= 0 and isinstance(currency, str) and len(currency) == 3 and currency.isalpha()
            except InvalidOperation:
                return False
        return False
    if dimension == "version":
        return isinstance(value, str) and bool(value.strip()) and value.strip().upper() not in {"UNKNOWN", "LATEST", "UNSPECIFIED"} and value[0].isalnum()
    if dimension == "dependencies":
        return isinstance(value, list) and all(isinstance(item, str) and item.strip() for item in value) or isinstance(value, dict) and isinstance(value.get("packages"), list) and all(isinstance(item, str) and item.strip() for item in value["packages"])
    if dimension == "maintenance":
        return value in {"active", "inactive", "archived", "unknown"} if isinstance(value, str) else False
    return False


def _dimension_supports_positive(dimension: str, value: Any) -> bool:
    """Whether a typed value can support a favorable result for this dimension."""
    if not _valid_dimension_value(dimension, value) or _is_negative(value):
        return False
    if dimension == "compatibility":
        return value is True or value == "compatible" or isinstance(value, dict) and value.get("status") == "compatible"
    if dimension == "security":
        return value is True or value == "no_known_findings" or isinstance(value, dict) and value.get("status") == "no_known_findings"
    if dimension == "maintenance":
        return value == "active"
    return True


def _dimension_is_unfavorable(dimension: str, value: Any) -> bool:
    if dimension == "compatibility":
        return value is False or value == "incompatible" or isinstance(value, dict) and value.get("status") == "incompatible"
    if dimension == "security":
        return value is False or value == "findings" or isinstance(value, dict) and value.get("status") == "findings"
    if dimension == "license":
        return isinstance(value, str) and value.strip().lower().replace(" ", "_") in {"not_licensed", "unlicensed", "denied"}
    if dimension == "maintenance":
        return value in {"inactive", "archived"}
    return False


def _normalized_evidence_value(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _evidence_is_current(item: dict[str, Any], evaluated_on: str) -> bool:
    observed = item.get("observed_on")
    if not observed or observed > evaluated_on:
        return False
    if item.get("state") == "synthetic":
        return item.get("validity") == "synthetic_fixture"
    if item.get("validity") == "revision_pinned":
        return bool(item.get("revision"))
    # Dated snapshots and mutable commercial/security facts are usable only on
    # their observation date. No generic TTL is inferred.
    return item.get("validity") in {"snapshot_only", "project_input", "scope_snapshot", "policy_snapshot", "current_on_evaluation_date"} and observed == evaluated_on


def _result_evidence_errors(
    *, candidate_id: str, result: dict[str, Any], evidence: dict[str, dict[str, Any]],
    result_type: str, evaluated_on: str, synthetic_project: bool,
    selected_subjects: set[str], expected_dimension: str | None = None,
) -> list[str]:
    errors: list[str] = []
    status = result["status"]
    positive = status in {"satisfied", "compatible"}
    negative = status in {"not_satisfied", "incompatible"}
    records = [evidence[eid] for eid in result["evidence_ids"] if eid in evidence]
    if positive and not records:
        return [f"candidate {candidate_id} {result_type} {result['reference_id']} cannot be confirmed without evidence"]
    if status == "unknown":
        return errors
    support = f"{result_type}:{result['reference_id']}"
    for item in records:
        if item.get("_duplicate"):
            continue
        state = item.get("state")
        if state == "unknown":
            errors.append(f"candidate {candidate_id} {support} cites UNKNOWN evidence")
            continue
        if not _evidence_is_current(item, evaluated_on):
            errors.append(f"candidate {candidate_id} {support} cites future, stale, or insufficiently valid evidence {item['id']}")
        if expected_dimension and item.get("dimension") != expected_dimension:
            errors.append(f"candidate {candidate_id} {support} requires evidence for dimension {expected_dimension}")
        if expected_dimension is None and item.get("dimension") not in (None, "general"):
            errors.append(f"candidate {candidate_id} {support} evidence dimension does not match a general result")
        if positive and expected_dimension and not _dimension_supports_positive(expected_dimension, item.get("value")):
            errors.append(f"candidate {candidate_id} evidence value is insufficient for positive {expected_dimension} result {support}")
        if positive and _is_negative(item.get("value")):
            errors.append(f"candidate {candidate_id} negative evidence cannot support positive result {support}")
        if item.get("subject_id") not in selected_subjects:
            errors.append(f"candidate {candidate_id} {support} evidence must identify a selected subject")
        if support not in item.get("supports", []):
            errors.append(f"candidate {candidate_id} evidence {item['id']} does not explicitly support {support}")
        if state == "synthetic":
            if not synthetic_project or item.get("validity") != "synthetic_fixture":
                errors.append(f"candidate {candidate_id} synthetic evidence cannot support a real-project result")
            continue
        if state not in _STATE_RANK or _STATE_RANK[state] < _STATE_RANK["verified"]:
            errors.append(f"candidate {candidate_id} {support} requires explicitly verified evidence, not {state}")
        dimension = item.get("dimension")
        if dimension and dimension != "general" and not _valid_dimension_value(dimension, item.get("value")):
            errors.append(f"candidate {candidate_id} evidence {item['id']} has a value outside the declared {dimension} domain")
        if negative and not _is_negative(item.get("value")):
            errors.append(f"candidate {candidate_id} negative result {support} requires a typed negative evidence value")
    if positive:
        values = [_normalized_evidence_value(item.get("value")) for item in records]
        if len(set(values)) > 1:
            errors.append(f"candidate {candidate_id} conflicting evidence cannot confirm positive result {support}")
    return errors


def _validate_assessment(data: Any, catalog: dict[str, Any]) -> tuple[list[str], dict[str, dict[str, Any]]]:
    errors = validate(packaged_schema("advisor-evaluation.schema.json"), data)
    if errors:
        return errors, {}
    assert isinstance(data, dict)
    finite_errors = _finite_numbers(data)
    if finite_errors:
        return finite_errors, {}
    if data["catalog_version"] != catalog["schema_version"]:
        errors.append("evaluation catalog version does not match the canonical catalog")
    if data["applicability"]["status"] == "not_applicable":
        return errors, {}
    if not data["requirements"]:
        errors.append("an applicable evaluation requires at least one explicit requirement")
    if not data["criteria"]:
        errors.append("an applicable evaluation requires at least one weighted criterion")
    if len(data["candidates"]) < 2:
        errors.append("an applicable comparison requires at least two explicit candidates")
    requirement_ids = _unique(data["requirements"], "id", "requirement", errors)
    requirement_specs = {item["id"]: item for item in data["requirements"]}
    criterion_ids = _unique(data["criteria"], "id", "criterion", errors)
    candidate_ids = _unique(data["candidates"], "candidate_id", "candidate", errors)
    weights = [Decimal(str(item["weight"])) for item in data["criteria"]]
    if any(weight < 0 for weight in weights):
        errors.append("criterion weights cannot be negative")
    if sum(weights, Decimal(0)) != Decimal(100):
        errors.append("criterion weights must sum to exactly 100")
    catalog_by_id = {item["id"]: item for item in catalog["candidates"]}
    resolved: dict[str, dict[str, Any]] = {}
    for assessment in data["candidates"]:
        identifier = assessment["candidate_id"]
        if identifier in resolved:
            continue
        if data["domain"] == "architecture":
            candidate = {"id": identifier, "kind": "architecture", "label": assessment["label"]}
            components = assessment["components"]
            if not assessment["label"] or not components["stack_id"]:
                errors.append(f"architecture candidate {identifier} requires a label and stack component")
            for key, expected in (("stack_id", "stack"), ("deployment_id", "deployment"), ("starter_id", "starter")):
                component_id = components[key]
                if component_id is not None and (component_id not in catalog_by_id or catalog_by_id[component_id]["kind"] != expected):
                    errors.append(f"architecture candidate {identifier} references invalid {expected} component {component_id}")
        else:
            candidate = catalog_by_id.get(identifier)
            if candidate is None:
                errors.append(f"candidate {identifier} is absent from the canonical catalog")
                continue
            if candidate["kind"] != data["domain"]:
                errors.append(f"candidate {identifier} has kind {candidate['kind']}, not {data['domain']}")
            if assessment["label"] is not None:
                errors.append(f"candidate {identifier} cannot override its canonical label")
            components = assessment["components"]
            if data["domain"] == "stack" and any(components.values()):
                errors.append(f"stack candidate {identifier} is a complete stack archetype and cannot declare component overrides")
            if data["domain"] in {"deployment", "starter"}:
                own_key = "deployment_id" if data["domain"] == "deployment" else "starter_id"
                if components[own_key] not in (None, identifier):
                    errors.append(f"{data['domain']} candidate {identifier} cannot substitute a different {own_key}")
                for key, expected in (("stack_id", "stack"), ("deployment_id", "deployment"), ("starter_id", "starter")):
                    component_id = components[key]
                    if component_id is not None and (component_id not in catalog_by_id or catalog_by_id[component_id]["kind"] != expected):
                        errors.append(f"candidate {identifier} references invalid {expected} component {component_id}")
        evidence = _evidence_map(catalog, candidate, assessment)
        assessment_evidence_ids = [item["id"] for item in assessment["evidence"]]
        if len(assessment_evidence_ids) != len(set(assessment_evidence_ids)):
            errors.append(f"candidate {identifier} assessment evidence IDs must be unique")
        canonical_evidence_ids = {item["id"] for item in catalog["evidence"]}
        for evidence_item in assessment["evidence"]:
            if evidence_item["id"] in canonical_evidence_ids:
                errors.append(f"candidate {identifier} cannot redefine canonical evidence {evidence_item['id']}")
            if evidence_item["state"] == "unknown" and evidence_item["confidence"] is not None:
                errors.append(f"candidate {identifier} unknown evidence cannot assert confidence")
            if evidence_item["state"] == "synthetic" and (not data["project"]["id"].startswith("synthetic-") or evidence_item["validity"] != "synthetic_fixture"):
                errors.append(f"candidate {identifier} synthetic evidence is restricted to explicitly named synthetic fixtures")
            if evidence_item.get("dimension") and evidence_item["state"] != "unknown" and evidence_item["value"] in (None, "UNKNOWN"):
                errors.append(f"candidate {identifier} assurance evidence for {evidence_item['dimension']} requires an explicit value")
            if evidence_item.get("dimension") not in (None, "general") and evidence_item["state"] not in {"unknown", "synthetic"} and not _valid_dimension_value(evidence_item["dimension"], evidence_item["value"]):
                errors.append(f"candidate {identifier} evidence {evidence_item['id']} value is outside the {evidence_item['dimension']} domain")
            if evidence_item.get("dimension"):
                selected_subjects = {identifier, *(value for value in assessment["components"].values() if value is not None)}
                if evidence_item.get("subject_id") not in selected_subjects:
                    errors.append(f"candidate {identifier} assurance evidence must name one selected subject_id")
            elif evidence_item.get("subject_id"):
                errors.append(f"candidate {identifier} evidence subject_id requires a dimension")
            if evidence_item["state"] not in {"unknown", "synthetic"} and (not evidence_item["source"] or not evidence_item["observed_on"]):
                errors.append(f"candidate {identifier} non-synthetic evidence needs source and observation date")
            if evidence_item.get("observed_on") and evidence_item["observed_on"] > data["evaluated_on"]:
                errors.append(f"candidate {identifier} evidence {evidence_item['id']} is dated after the evaluation")
            if evidence_item["state"] not in {"unknown", "synthetic"} and not evidence_item.get("supports"):
                errors.append(f"candidate {identifier} evidence {evidence_item['id']} must explicitly declare supported references")
        for eid, item in evidence.items():
            if item.get("_duplicate"):
                errors.append(f"assessment {identifier} attempts to replace canonical evidence {eid}")
        component_candidates = {}
        for component_key, component_kind in (("stack_id", "stack"), ("deployment_id", "deployment"), ("starter_id", "starter")):
            component_id = assessment["components"][component_key]
            if component_id is not None and component_id in catalog_by_id:
                component_candidates[component_kind] = catalog_by_id[component_id]
        if data["domain"] in {"deployment", "starter"}:
            component_kind = data["domain"]
            component_candidates[component_kind] = candidate
        resolved[identifier] = {**candidate, "_assessment": assessment, "_evidence": evidence, "_component_candidates": component_candidates}
        req_results = assessment["requirements"]
        req_ids = _unique(req_results, "reference_id", f"requirement result for {identifier}", errors)
        if req_ids != requirement_ids:
            errors.append(f"candidate {identifier} requirement results must cover each requirement exactly once")
        score_results = assessment["scores"]
        score_ids = _unique(score_results, "criterion_id", f"score for {identifier}", errors)
        if score_ids != criterion_ids:
            errors.append(f"candidate {identifier} scores must cover each criterion exactly once")
        for item in [*req_results, *assessment["compatibility"], *score_results]:
            for eid in item["evidence_ids"]:
                if eid not in evidence:
                    errors.append(f"candidate {identifier} references evidence outside its catalog/input scope: {eid}")
        for result in req_results:
            if result["status"] not in {"satisfied", "not_satisfied", "unknown"}:
                errors.append(f"candidate {identifier} has an invalid requirement status")
            if result["status"] != "unknown" and not result["evidence_ids"]:
                errors.append(f"candidate {identifier} requirement {result['reference_id']} needs evidence")
            requirement_dimension = {"security": "security", "cost": "cost", "compatibility": "compatibility"}.get(requirement_specs[result["reference_id"]]["kind"])
            errors.extend(_result_evidence_errors(candidate_id=identifier, result=result, evidence=evidence, result_type="requirement", evaluated_on=data["evaluated_on"], synthetic_project=data["project"]["id"].startswith("synthetic-"), selected_subjects={identifier, *(value for value in assessment["components"].values() if value is not None)}, expected_dimension=requirement_dimension))
        for result in assessment["compatibility"]:
            if result["status"] not in {"compatible", "incompatible", "unknown"}:
                errors.append(f"candidate {identifier} has an invalid compatibility status")
            if result["status"] != "unknown" and not result["evidence_ids"]:
                errors.append(f"candidate {identifier} compatibility {result['reference_id']} needs evidence")
            pair_subjects = set(result["reference_id"].split("+"))
            errors.extend(_result_evidence_errors(candidate_id=identifier, result=result, evidence=evidence, result_type="compatibility", evaluated_on=data["evaluated_on"], synthetic_project=data["project"]["id"].startswith("synthetic-"), selected_subjects=pair_subjects, expected_dimension="compatibility"))
        for score in score_results:
            if score["state"] == "unknown":
                if score["value"] is not None:
                    errors.append(f"candidate {identifier} unknown score {score['criterion_id']} must not have a numeric value")
            elif score["value"] is None or not score["evidence_ids"]:
                errors.append(f"candidate {identifier} score {score['criterion_id']} requires a finite value and evidence")
            else:
                support = f"criterion:{score['criterion_id']}"
                score_evidence = [evidence[eid] for eid in score["evidence_ids"] if eid in evidence]
                if not score_evidence:
                    errors.append(f"candidate {identifier} score {score['criterion_id']} has no resolvable evidence")
                for item in score_evidence:
                    state = item.get("state")
                    if state == "unknown":
                        errors.append(f"candidate {identifier} score {score['criterion_id']} cites UNKNOWN evidence")
                    elif state == "synthetic":
                        if not data["project"]["id"].startswith("synthetic-") or item.get("validity") != "synthetic_fixture":
                            errors.append(f"candidate {identifier} synthetic score evidence cannot support a real project")
                        elif support not in item.get("supports", []):
                            errors.append(f"candidate {identifier} synthetic evidence {item['id']} is not scoped to {support}")
                        if score["state"] != "synthetic":
                            errors.append(f"candidate {identifier} score state {score['state']} cannot elevate synthetic evidence")
                    else:
                        if not _evidence_is_current(item, data["evaluated_on"]):
                            errors.append(f"candidate {identifier} score cites future, stale, or insufficiently valid evidence {item['id']}")
                        if support not in item.get("supports", []):
                            errors.append(f"candidate {identifier} evidence {item['id']} does not explicitly support {support}")
                        if _STATE_RANK.get(score["state"], 0) > _STATE_RANK.get(state, 0):
                            errors.append(f"candidate {identifier} score state {score['state']} overstates evidence state {state}")
                        if item.get("subject_id") not in {identifier, *(value for value in assessment["components"].values() if value is not None)}:
                            errors.append(f"candidate {identifier} score evidence must identify a selected subject")
        if data["domain"] in {"architecture", "deployment", "starter"}:
            own_key = "deployment_id" if data["domain"] == "deployment" else "starter_id" if data["domain"] == "starter" else None
            component_ids = [value for key, value in assessment["components"].items() if value is not None and key != own_key]
            if data["domain"] in {"deployment", "starter"}:
                component_ids.append(identifier)
            expected_pairs = {"+".join(sorted((left, right))) for i, left in enumerate(component_ids) for right in component_ids[i + 1:]}
            compat_ids = _unique(assessment["compatibility"], "reference_id", f"compatibility result for {identifier}", errors)
            if compat_ids != expected_pairs:
                errors.append(f"{data['domain']} candidate {identifier} must assess every explicit component pair exactly once")
        elif assessment["compatibility"]:
            errors.append(f"stack candidate {identifier} must represent a complete architecture without separate component pairs")
    if data["domain"] == "architecture":
        if len(candidate_ids) != len(data["candidates"]):
            errors.append("architecture candidate IDs must be unique")
    return errors, resolved


def _score_candidate(
    assessment: dict[str, Any],
    requirements: dict[str, dict[str, Any]],
    criteria: dict[str, dict[str, Any]],
    *,
    domain: str,
    catalog_candidate: dict[str, Any],
    component_candidates: dict[str, dict[str, Any]] | None = None,
    synthetic_project: bool = False,
    evidence_records: list[dict[str, Any]] | None = None,
    evaluated_on: str = "",
) -> dict[str, Any]:
    requirement_results = {item["reference_id"]: item for item in assessment["requirements"]}
    compatibility_results = assessment["compatibility"]
    score_results = {item["criterion_id"]: item for item in assessment["scores"]}
    reasons: list[str] = []
    hard_failures = [rid for rid, result in requirement_results.items() if requirements[rid]["mandatory"] and result["status"] == "not_satisfied"]
    hard_unknowns = [rid for rid, result in requirement_results.items() if requirements[rid]["mandatory"] and result["status"] == "unknown"]
    incompatible = [item["reference_id"] for item in compatibility_results if item["status"] == "incompatible"]
    unknown_compatibility = [item["reference_id"] for item in compatibility_results if item["status"] == "unknown"]
    unknown_scores = [cid for cid, score in score_results.items() if score["state"] == "unknown" or score["value"] is None]
    if hard_failures:
        reasons.append("mandatory requirements not satisfied: " + ", ".join(sorted(hard_failures)))
    if hard_unknowns:
        reasons.append("mandatory requirements are unknown: " + ", ".join(sorted(hard_unknowns)))
    if incompatible:
        reasons.append("incompatible component pairs: " + ", ".join(sorted(incompatible)))
    if unknown_compatibility:
        reasons.append("compatibility needs evidence: " + ", ".join(sorted(unknown_compatibility)))
    if unknown_scores:
        reasons.append("scores are unknown: " + ", ".join(sorted(unknown_scores)))
    meta_unknowns: list[str] = []
    meta_failures: list[str] = []
    metadata_candidates = []
    if domain in {"stack", "deployment", "starter"}:
        metadata_candidates.append(catalog_candidate)
    if component_candidates:
        metadata_candidates.extend(component_candidates.values())
    seen_metadata: set[str] = set()
    for component in metadata_candidates:
        if component["id"] in seen_metadata:
            continue
        seen_metadata.add(component["id"])
        # The canonical no-starter option is an approach, not a third-party component.
        # Its feature/security/cost obligations remain project requirements and readiness checks.
        if component["id"] == "starter-none":
            continue
        component_id = component["id"]
        for attr in _CRITICAL_BY_KIND.get(component["kind"], ()):
            declared = component["attributes"].get(attr)
            if declared == "not_applicable_for_external_starter":
                continue
            declared_unknown = declared in (None, "UNKNOWN")
            assessed = [item for item in assessment["evidence"] if item.get("dimension") == attr and item.get("subject_id") == component_id]
            eligible = [
                item for item in assessed
                if f"dimension:{attr}" in item.get("supports", [])
                and item.get("state") in ({"verified", "synthetic"} if synthetic_project else {"verified"})
                and (item.get("state") != "synthetic" or item.get("validity") == "synthetic_fixture")
                and _valid_dimension_value(attr, item.get("value"))
                and _dimension_supports_positive(attr, item.get("value"))
                and _evidence_is_current(item, evaluated_on)
            ]
            if declared_unknown:
                usable = eligible
            else:
                canonical_ids = set(component.get("evidence_ids", []))
                canonical_facts = [
                    item for item in evidence_records or []
                    if item.get("id") in canonical_ids
                    and item.get("dimension") == attr
                    and item.get("subject_id") == component_id
                    and f"dimension:{attr}" in item.get("supports", [])
                    and item.get("state") == "verified"
                    and _normalized_evidence_value(item.get("value")) == _normalized_evidence_value(declared)
                    and _dimension_supports_positive(attr, item.get("value"))
                    and _evidence_is_current(item, evaluated_on)
                ]
                usable = canonical_facts
                if _dimension_is_unfavorable(attr, declared):
                    meta_failures.append(f"{component_id}:{attr}")
                if assessed and any(_normalized_evidence_value(item.get("value")) != _normalized_evidence_value(declared) for item in assessed):
                    meta_unknowns.append(f"{component_id}:{attr}:conflicting_evidence")
            if not usable:
                meta_unknowns.append(f"{component_id}:{attr}")
            values = {_normalized_evidence_value(item.get("value")) for item in [*eligible, *assessed]}
            if len(values) > 1:
                meta_unknowns.append(f"{component_id}:{attr}:conflicting_evidence")
    if meta_unknowns:
        reasons.append("component metadata requires independent verification: " + ", ".join(sorted(meta_unknowns)))
    if meta_failures:
        reasons.append("critical component attributes are known to be unfavorable: " + ", ".join(sorted(meta_failures)))
    excluded = bool(hard_failures or incompatible or meta_failures)
    needs_review = bool(hard_unknowns or unknown_compatibility or unknown_scores or meta_unknowns)
    weights = {key: Decimal(str(item["weight"])) for key, item in criteria.items()}
    assessed_weight = sum((weights[key] for key, score in score_results.items() if score["state"] != "unknown" and score["value"] is not None), Decimal(0))
    coverage = (assessed_weight / Decimal(100) * Decimal(100)).quantize(_QUANT, rounding=ROUND_HALF_UP)
    final_score: Decimal | None = None
    if assessed_weight == Decimal(100) and not unknown_scores:
        raw = sum((Decimal(str(score_results[key]["value"])) * weights[key] for key in weights), Decimal(0)) / Decimal(100)
        final_score = raw.quantize(_QUANT, rounding=ROUND_HALF_UP)
    if excluded:
        status = "EXCLUDED"
    elif needs_review:
        status = "NEEDS_REVIEW"
    else:
        status = "ELIGIBLE"
    evidence_weight: dict[str, Decimal] = {state: Decimal(0) for state in ("verified", "reported", "estimated", "synthetic", "unknown")}
    for criterion_id, score_item in score_results.items():
        evidence_weight[score_item["state"]] += weights[criterion_id]
    return {
        "candidate_id": catalog_candidate["id"],
        "label": catalog_candidate["label"],
        "status": status,
        "score_0_to_5": str(final_score) if final_score is not None else None,
        "evidence_coverage_percent": str(coverage),
        "evidence_weight_by_state": {key: str(value.quantize(_QUANT)) for key, value in evidence_weight.items()},
        "components": assessment["components"],
        "assessment_evidence": [{key: item[key] for key in ("id", "claim", "state", "source", "observed_on", "revision", "validity", "dimension") if key in item} for item in assessment["evidence"]],
        "evidence": evidence_records or [],
        "criteria_scores": [
            {"criterion_id": key, "weight": str(weights[key]), "value": score_results[key]["value"], "evidence_state": score_results[key]["state"], "rationale": score_results[key]["rationale"], "evidence_ids": score_results[key]["evidence_ids"]}
            for key in sorted(weights)
        ],
        "requirement_results": [requirement_results[key] for key in sorted(requirements)],
        "compatibility_results": compatibility_results,
        "catalog_candidate": catalog_candidate,
        "reasons": reasons,
    }


def evaluate_advice(domain: str, data: Any) -> dict[str, Any]:
    """Evaluate an explicit candidate set; no remote access or external effects."""
    try:
        catalog, catalog_digest = load_candidate_catalog()
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return {"status": "BLOCKED", "error": "canonical advisor catalog is unavailable", "details": type(exc).__name__}
    catalog_errors = validate_candidate_catalog(catalog)
    if catalog_errors:
        return {"status": "BLOCKED", "error": "canonical advisor catalog is invalid", "errors": catalog_errors}
    if not isinstance(data, dict):
        return {"status": "INVALID", "errors": ["evaluation input must be an object"]}
    if data.get("domain") != domain:
        return {"status": "INVALID", "errors": ["CLI advisor and evaluation domain do not match"]}
    try:
        errors, resolved = _validate_assessment(data, catalog)
    except (KeyError, TypeError, ValueError, ArithmeticError) as exc:
        return {"status": "INVALID", "errors": ["malformed advisor evaluation", type(exc).__name__]}
    if errors:
        return {"status": "INVALID", "errors": sorted(set(errors))}
    input_digest = hashlib.sha256(_canonical(data)).hexdigest()
    evaluation_digest = hashlib.sha256(_canonical({"input_sha256": input_digest, "catalog_sha256": catalog_digest, "policy_version": POLICY_VERSION})).hexdigest()
    base = {
        "evaluation_id": data["evaluation_id"],
        "domain": domain,
        "project": data["project"],
        "activity": data["activity"],
        "evaluated_on": data["evaluated_on"],
        "catalog": {"id": catalog["catalog_id"], "version": catalog["schema_version"], "sha256": catalog_digest, "observed_on": catalog["observed_on"]},
        "input_sha256": input_digest,
        "evaluation_identity": {"policy_version": POLICY_VERSION, "sha256": evaluation_digest},
        "evidence_semantics": {"assessments": "input declarations with explicit subject and reference scope", "checks": "schema, typed value domain, scope, evidence state and dated validity", "source_authenticity": "not independently authenticated by this local evaluator", "independent_architecture_review": "not performed"},
        "approval_granted": False,
        "readiness_granted": False,
        "execution_authorized": False,
    }
    if data["applicability"]["status"] == "not_applicable":
        return {**base, "status": "NOT_APPLICABLE", "applicability": data["applicability"], "candidates": [], "recommendation": None, "warnings": []}
    requirements = {item["id"]: item for item in data["requirements"]}
    criteria = {item["id"]: item for item in data["criteria"]}
    catalog_by_id = {item["id"]: item for item in catalog["candidates"]}
    catalog_evidence_by_id = {item["id"]: item for item in catalog["evidence"]}
    results: list[dict[str, Any]] = []
    for candidate_id, resolved_candidate in resolved.items():
        catalog_candidate = catalog_by_id.get(candidate_id)
        if catalog_candidate is None:
            catalog_candidate = {key: value for key, value in resolved_candidate.items() if not key.startswith("_")}
        evidence_scope = dict(resolved_candidate["_evidence"])
        for component in [catalog_candidate, *(resolved_candidate.get("_component_candidates") or {}).values()]:
            for evidence_id in component.get("evidence_ids", []):
                if evidence_id in catalog_evidence_by_id:
                    evidence_scope.setdefault(evidence_id, catalog_evidence_by_id[evidence_id])
            for feature in component.get("features", {}).values():
                for evidence_id in feature.get("evidence_ids", []):
                    if evidence_id in catalog_evidence_by_id:
                        evidence_scope.setdefault(evidence_id, catalog_evidence_by_id[evidence_id])
        evidence_records = [evidence_scope[key] for key in sorted(evidence_scope) if not evidence_scope[key].get("_duplicate")]
        result = _score_candidate(resolved_candidate["_assessment"], requirements, criteria, domain=domain, catalog_candidate=catalog_candidate, component_candidates=resolved_candidate.get("_component_candidates"), synthetic_project=data["project"]["id"].startswith("synthetic-"), evidence_records=evidence_records, evaluated_on=data["evaluated_on"])
        results.append(result)
    catalog_current = catalog["observed_on"] == data["evaluated_on"]
    if not catalog_current:
        for result in results:
            if result["status"] == "ELIGIBLE":
                result["status"] = "NEEDS_REVIEW"
                result["reasons"].append("canonical catalog is a dated snapshot without freshness evidence for this evaluation date")
    ranked = sorted(results, key=lambda item: ({"ELIGIBLE": 0, "NEEDS_REVIEW": 1, "EXCLUDED": 2}.get(item["status"], 3), item["score_0_to_5"] is None, -Decimal(item["score_0_to_5"]) if item["score_0_to_5"] is not None else Decimal(0), item["candidate_id"]))
    eligible = [item for item in results if item["status"] == "ELIGIBLE" and item["score_0_to_5"] is not None]
    unresolved_competitors = [item for item in results if item["status"] == "NEEDS_REVIEW"]
    if not eligible and not unresolved_competitors:
        status, recommendation, ties = "BLOCKED", None, []
    elif not eligible:
        status, recommendation, ties = "NEEDS_REVIEW", None, []
    else:
        highest = max(Decimal(item["score_0_to_5"]) for item in eligible)
        tied = sorted(item["candidate_id"] for item in eligible if Decimal(item["score_0_to_5"]) == highest)
        if len(tied) > 1:
            status, recommendation, ties = "NEEDS_REVIEW", None, tied
        elif unresolved_competitors:
            status, recommendation, ties = "NEEDS_REVIEW", None, []
        else:
            status, recommendation, ties = "RECOMMENDED", tied[0], []
    warnings = []
    if domain == "starter":
        warnings.append("Catalog statements about features are owner-reported; security, cost and project compatibility remain independent checks.")
    if status == "NEEDS_REVIEW":
        warnings.append("No confirmed recommendation is available until the listed unknowns, tie or evidence gaps are resolved.")
    if any(item["state"] == "synthetic" for candidate in data["candidates"] for item in candidate["evidence"]):
        warnings.append("This is a synthetic fixture evaluation; its scores and claims are not evidence for a real project.")
    proposal = None
    if status == "RECOMMENDED" and recommendation is not None:
        proposal = {"state": "recommendation_only", "candidate_id": recommendation, "project_id": data["project"]["id"], "evaluation_id": data["evaluation_id"], "input_sha256": input_digest, "evaluation_sha256": evaluation_digest, "catalog_id": catalog["catalog_id"], "catalog_version": catalog["schema_version"], "catalog_sha256": catalog_digest, "approval_required": True, "readiness_evaluated": False, "manifest_mutation_performed": False, "execution_authorized": False}
    return {
        **base,
        "status": status,
        "applicability": {"status": "applicable", "rationale": data["applicability"]["rationale"]},
        "criteria": data["criteria"],
        "mandatory_constraints_applied_before_scoring": True,
        "unknown_values_filled": False,
        "score_method": "Decimal weighted mean, score range 0..5, half-up rounding to 2 decimals; only explicitly supplied scores count.",
        "candidate_comparability": "all candidates need equal 100% score coverage for confirmed ranking; unknown coverage is not imputed",
        "candidates": ranked,
        "recommendation": recommendation,
        "proposal": proposal,
        "ties": ties,
        "warnings": warnings,
    }
