"""Local CI/CD cost estimation and provider-neutral AI work planning."""
from __future__ import annotations

from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP, InvalidOperation
from importlib.resources import files
import json
from typing import Any

from specforge.contracts import packaged_schema, validate

ZERO = Decimal("0")
MONEY_QUANTUM = Decimal("0.00000001")
SCENARIOS = ("low", "base", "high")


def _load_rates() -> dict[str, Any]:
    return json.loads(files("specforge").joinpath("catalogs/cicd-rates.v1.json").read_text(encoding="utf-8"))


def _validate_rates(rates: Any) -> list[str]:
    errors = validate(packaged_schema("cicd-rate-catalog.schema.json"), rates)
    if errors:
        return errors
    evidence_ids = [item["id"] for item in rates["evidence"]]
    runner_ids = [item["sku"] for item in rates["runner_rates"]]
    storage_ids = [item["id"] for item in rates["storage_rates"]]
    plan_ids = [item["plan_id"] for item in rates["plan_allowances"]]
    for label, values in (("evidence", evidence_ids), ("runner SKU", runner_ids), ("storage", storage_ids), ("plan", plan_ids)):
        if len(values) != len(set(values)):
            errors.append(f"rate catalog {label} identifiers must be unique")
    declared = set(evidence_ids)
    for item in [*rates["runner_rates"], *rates["storage_rates"], *rates["plan_allowances"]]:
        if item["evidence_id"] not in declared:
            errors.append(f"rate catalog item references absent evidence {item['evidence_id']}")
    return errors


def _money(value: Decimal) -> str:
    rounded = value.quantize(MONEY_QUANTUM, rounding=ROUND_HALF_UP)
    return format(rounded.normalize(), "f")


def _job_minutes(job: dict[str, Any], scenario: str) -> int | None:
    value = job["minutes_per_run"]
    if value is None or job["duration_state"] == "unknown":
        return None
    return int(Decimal(str(value)).to_integral_value(rounding=ROUND_CEILING))


def _pipeline_cost(pipeline: dict[str, Any], rates: dict[str, Any]) -> dict[str, Any]:
    runner_rates = {item["sku"]: item for item in rates["runner_rates"]}
    storage_rates = {item["id"]: item for item in rates["storage_rates"]}
    scenarios: dict[str, Any] = {}
    for scenario in SCENARIOS:
        job_rows = []
        total_minutes = 0
        compute_cost = ZERO
        unknown: list[str] = []
        for job in pipeline["jobs"]:
            minutes = _job_minutes(job, scenario)
            runs = job["runs"][scenario]
            rate_record = runner_rates.get(job["runner_sku"])
            rate = Decimal(rate_record["usd_per_minute"]) if rate_record else None
            if minutes is None or rate is None:
                unknown.append(job["id"])
                job_cost = None
                rounded_minutes = None if minutes is None else minutes * runs
            else:
                rounded_minutes = minutes * runs
                job_cost = rate * Decimal(rounded_minutes)
                compute_cost += job_cost
                total_minutes += rounded_minutes
            job_rows.append({"job_id": job["id"], "runner_sku": job["runner_sku"], "rounded_minutes": rounded_minutes, "compute_usd": _money(job_cost) if job_cost is not None else None, "rate_usd_per_minute": rate_record["usd_per_minute"] if rate_record else None, "rate_evidence_id": rate_record["evidence_id"] if rate_record else None, "rate_state": "catalog_snapshot" if rate is not None else "unknown"})
        storage = pipeline["storage"]
        storage_cost = ZERO
        storage_unknown: list[str] = []
        storage_rows = []
        for key, sku in (("artifact_gb_month", "artifact-package-storage"), ("cache_gb_month", "actions-cache-storage"), ("custom_image_gb_month", "custom-image-storage")):
            amount = storage[key]
            rate_record = storage_rates.get(sku)
            rate = Decimal(rate_record["usd_per_gb_month"]) if rate_record else None
            if amount is None or rate is None or storage["evidence_state"] == "unknown":
                storage_unknown.append(key)
                storage_rows.append({"usage_field": key, "gb_month": amount, "usd_per_gb_month": rate_record["usd_per_gb_month"] if rate_record else None, "gross_usd": None, "rate_evidence_id": rate_record["evidence_id"] if rate_record else None, "state": "unknown"})
            else:
                gross = Decimal(str(amount)) * rate
                storage_cost += gross
                storage_rows.append({"usage_field": key, "gb_month": amount, "usd_per_gb_month": rate_record["usd_per_gb_month"], "gross_usd": _money(gross), "rate_evidence_id": rate_record["evidence_id"], "state": storage["evidence_state"]})
        scenarios[scenario] = {"jobs": job_rows, "compute_minutes": total_minutes if not unknown else None, "compute_gross_usd": _money(compute_cost) if not unknown else None, "storage": storage_rows, "storage_positive_usage": any(item["gb_month"] is not None and Decimal(str(item["gb_month"])) > ZERO for item in storage_rows), "storage_gross_usd": _money(storage_cost) if not storage_unknown else None, "gross_total_usd": _money(compute_cost + storage_cost) if not unknown and not storage_unknown else None, "unknown_jobs": unknown, "unknown_storage": storage_unknown}
    return scenarios


def _validate_cicd(data: Any) -> list[str]:
    errors = validate(packaged_schema("cicd-plan.schema.json"), data)
    if errors:
        return errors
    try:
        if data["billing_period"]["end"] < data["billing_period"]["start"]:
            errors.append("billing period end precedes start")
        if data["budget"]["additional_usd"] is None and data["budget"]["evidence_state"] != "unknown":
            errors.append("known budget requires a numeric additional_usd value")
        for pipe_name in ("baseline", "proposed"):
            pipe = data[pipe_name]
            ids = [item["id"] for item in pipe["jobs"]]
            if len(ids) != len(set(ids)):
                errors.append(f"{pipe_name} job IDs must be unique")
            for job in pipe["jobs"]:
                runs = job["runs"]
                if not runs["low"] <= runs["base"] <= runs["high"]:
                    errors.append(f"{pipe_name}/{job['id']} runs must satisfy low <= base <= high")
                if job["minutes_per_run"] is None and job["duration_state"] != "unknown":
                    errors.append(f"{pipe_name}/{job['id']} missing duration must be marked unknown")
        if any(Decimal(str(data["shared_usage"][key])) < ZERO for key in ("included_compute_usd", "other_repositories_usd", "project_other_usage_usd") if data["shared_usage"][key] is not None):
            errors.append("shared usage amounts cannot be negative")
        if Decimal(data["budget"]["additional_usd"] or "0") < ZERO:
            errors.append("additional budget cannot be negative")
    except (KeyError, TypeError, ValueError, InvalidOperation):
        errors.append("CI/CD plan contains malformed semantic values")
    return errors


def _incremental(scenario: dict[str, Any], shared: dict[str, Any]) -> tuple[str | None, str]:
    if scenario["gross_total_usd"] is None:
        return None, "unknown"
    vals = [shared["included_compute_usd"], shared["other_repositories_usd"], shared["project_other_usage_usd"]]
    if shared["evidence_state"] not in {"verified", "reported", "estimated", "synthetic"} or any(value is None for value in vals):
        return None, "unknown"
    used = Decimal(shared["other_repositories_usd"]) + Decimal(shared["project_other_usage_usd"]) + Decimal(scenario["compute_gross_usd"])
    overflow = max(ZERO, used - Decimal(shared["included_compute_usd"]))
    # The current input contract does not include project/other-repository storage
    # consumption or a verified plan allowance, so positive storage is not classified
    # as billable or included.
    if scenario["storage_positive_usage"]:
        return None, "unknown_storage_allowance"
    state = "synthetic_scenario" if shared["evidence_state"] == "synthetic" else "estimated_from_supplied_shared_usage"
    return _money(overflow), state


def estimate_cicd(data: Any) -> dict[str, Any]:
    """Estimate local scenarios only. This function never invokes CI or a remote service."""
    errors = _validate_cicd(data)
    if errors:
        return {"status": "INVALID", "errors": errors, "remote_execution_authorized": False}
    try:
        rates = _load_rates()
        rate_errors = _validate_rates(rates)
        if rate_errors:
            return {"status": "BLOCKED", "errors": ["canonical rate catalog invalid", *rate_errors], "remote_execution_authorized": False}
        outputs = {}
        for plan_name in ("baseline", "proposed"):
            pipeline = _pipeline_cost(data[plan_name], rates)
            for scenario in SCENARIOS:
                incremental, state = _incremental(pipeline[scenario], data["shared_usage"])
                pipeline[scenario]["incremental_additional_usd"] = incremental
                pipeline[scenario]["incremental_state"] = state
                pipeline[scenario]["additional_budget_usd"] = data["budget"]["additional_usd"]
                budget_known = data["budget"]["evidence_state"] != "unknown" and data["budget"]["additional_usd"] is not None
                pipeline[scenario]["budget_exceeded"] = incremental is not None and budget_known and Decimal(incremental) > Decimal(data["budget"]["additional_usd"])
            outputs[plan_name] = pipeline
        proposed = outputs["proposed"]
        if any(item["budget_exceeded"] for item in proposed.values()):
            status = "BLOCKED"
        elif data["shared_usage"]["evidence_state"] in {"unknown", "synthetic"} or data["budget"]["evidence_state"] == "unknown" or any(item["incremental_additional_usd"] is None for item in proposed.values()) or data["budget"]["additional_usd"] is None:
            status = "NEEDS_REVIEW"
        else:
            status = "ESTIMATED"
        return {"status": status, "plan_id": data["plan_id"], "evaluated_on": data["evaluated_on"], "billing_period": data["billing_period"], "rate_catalog": {"id": rates["catalog_id"], "version": rates["schema_version"], "observed_on": rates["observed_on"], "minute_rounding": rates["minute_rounding"], "evidence": rates["evidence"]}, "shared_usage": data["shared_usage"], "budget": data["budget"], "scenarios": outputs, "remote_execution_authorized": False, "notes": ["Shared usage is supplied input, not account-inspected entitlement.", "Positive storage cost is shown as gross catalog-valued use; payable incremental storage remains unknown without plan allowance and shared-storage usage evidence.", "Rate snapshots must be revalidated before an operational decision."]}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError, InvalidOperation) as exc:
        return {"status": "BLOCKED", "errors": ["local estimate could not be completed", type(exc).__name__], "remote_execution_authorized": False}


def audit_cicd(data: Any) -> dict[str, Any]:
    estimate = estimate_cicd(data)
    if estimate["status"] == "INVALID" or estimate["status"] == "BLOCKED":
        return estimate
    def jobs(pipeline: dict[str, Any]) -> dict[str, dict[str, Any]]:
        return {job["id"]: job for job in pipeline["jobs"]}
    before, after = jobs(data["baseline"]), jobs(data["proposed"])
    changes = []
    for jid in sorted(before.keys() | after.keys()):
        old, new = before.get(jid), after.get(jid)
        if old is None:
            changes.append({"job_id": jid, "change": "added", "security_gate_change": "added" if new["security_gates"] else "none"})
            continue
        if new is None:
            changes.append({"job_id": jid, "change": "removed", "security_gate_change": "removed" if old["security_gates"] else "none"})
            continue
        fields = {key: {"baseline": old[key], "proposed": new[key]} for key in ("runner_sku", "minutes_per_run", "runs", "triggers", "security_gates", "deployment_scope", "cancels_redundant") if old[key] != new[key]}
        if fields:
            changes.append({"job_id": jid, "change": "modified", "fields": fields, "security_gate_change": "removed" if set(old["security_gates"]) - set(new["security_gates"]) else "added" if set(new["security_gates"]) - set(old["security_gates"]) else "none"})
    baseline_storage = data["baseline"]["storage"]
    proposed_storage = data["proposed"]["storage"]
    if baseline_storage != proposed_storage:
        changes.append({"job_id": None, "change": "pipeline_storage_modified", "fields": {key: {"baseline": baseline_storage[key], "proposed": proposed_storage[key]} for key in baseline_storage if baseline_storage[key] != proposed_storage[key]}})
    if any(item.get("security_gate_change") == "removed" for item in changes):
        status = "BLOCKED"
    else:
        status = estimate["status"]
    return {**estimate, "status": status, "changes": changes, "cost_delta_by_scenario_usd": {s: _delta(estimate["scenarios"]["proposed"][s]["incremental_additional_usd"], estimate["scenarios"]["baseline"][s]["incremental_additional_usd"]) for s in SCENARIOS}, "remote_execution_authorized": False}


def _delta(proposed: str | None, baseline: str | None) -> str | None:
    if proposed is None or baseline is None:
        return None
    return _money(Decimal(proposed) - Decimal(baseline))


def plan_ai(data: Any) -> dict[str, Any]:
    errors = validate(packaged_schema("ai-resource-plan.schema.json"), data)
    if errors:
        return {"status": "INVALID", "errors": errors, "execution_authorized": False}
    try:
        limits = data["limits"]
        consumption = data["consumption"]
        if limits["maximum_retries"] >= limits["maximum_iterations"]:
            return {"status": "INVALID", "errors": ["retry allowance must be less than the total iteration limit"], "execution_authorized": False}
        if limits["maximum_retries"] > 2:
            return {"status": "INVALID", "errors": ["retry allowance cannot exceed the authorized maximum of two"], "execution_authorized": False}
        risk = data["task"]["risk"]
        complexity = data["task"]["complexity"]
        minimum = "high" if risk in {"high", "critical"} or complexity in {"high", "very_high"} else "medium" if risk == "moderate" or complexity == "moderate" else "low"
        available = data["model"]["host_verified_effort_levels"]
        requested = data["model"]["requested_effort"]
        if requested == "unknown":
            effort_state, recommended = "unknown", minimum
        else:
            effort_state = "verified" if requested in available and data["model"]["capability_state"] == "verified" else "unverified"
            rank = {"low": 0, "medium": 1, "high": 2, "highest": 3}
            recommended = requested if rank[requested] >= rank[minimum] else minimum
        budget = consumption["additional_budget_usd"]
        positive_spend = budget is not None and Decimal(budget) > ZERO
        if positive_spend:
            status = "BLOCKED"
            reason = "positive additional spend is not authorized by the Sprint 004 USD 0 budget"
        elif consumption["mode"] == "metered":
            status, reason = "BLOCKED", "metered execution is outside the zero additional-spend authorization"
        elif budget is None or consumption["budget_evidence_state"] == "unknown":
            status, reason = "NEEDS_REVIEW", "additional budget is unknown; no spend is authorized"
        elif consumption["mode"] in {"credit", "seat"}:
            status, reason = "NEEDS_REVIEW", "credit/seat capacity requires verified, task-applicable evidence; no remaining balance is inferred"
        elif consumption["mode"] == "unknown":
            status, reason = "NEEDS_REVIEW", "consumption mode and applicable entitlement are unknown; no additional spend is authorized"
        elif consumption["mode"] == "included" and not consumption["included_manual_work_authorized"]:
            status, reason = "BLOCKED", "included manual work is not explicitly authorized in this plan"
        elif requested != "unknown" and {"low": 0, "medium": 1, "high": 2, "highest": 3}[requested] < {"low": 0, "medium": 1, "high": 2, "highest": 3}[minimum]:
            status, reason = "NEEDS_REVIEW", "requested effort is below the level recommended for the declared risk and complexity; the host is never changed automatically"
        elif effort_state != "verified":
            status, reason = "NEEDS_REVIEW", "host capability or requested effort is not verified"
        elif consumption["quota_state"] == "unknown" and not (consumption["mode"] == "included" and consumption["included_manual_work_authorized"]):
            status, reason = "NEEDS_REVIEW", "quota is unknown; planning does not infer remaining balance"
        else:
            status, reason = "PLANNED", "bounded provider-neutral plan; no agent runtime or quota enforcement is performed"
        return {"status": status, "plan_id": data["plan_id"], "task": data["task"], "model": {"requested_identifier": data["model"]["requested_identifier"], "requested_effort": requested, "minimum_effort_for_declared_risk": minimum, "recommended_effort_if_host_supports_it": recommended, "capability_state": data["model"]["capability_state"], "capability_evidence": data["model"]["capability_evidence"], "host_verified_effort_levels": available, "effort_state": effort_state}, "consumption": consumption, "limits": limits, "iteration_semantics": "maximum_iterations includes retries; retries count against the total limit", "reason": reason, "preconditions": data["preconditions"], "escalation": data["escalation"], "stop_conditions": data["stop_conditions"], "context_references": data["context_references"], "checkpoint_policy": data["checkpoint_policy"], "approval_granted": False, "execution_authorized": False, "external_effect_performed": False}
    except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
        return {"status": "INVALID", "errors": ["AI plan contains malformed semantic values", type(exc).__name__], "execution_authorized": False}
