"""Local CI/CD cost estimation and provider-neutral AI work planning."""
from __future__ import annotations

from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP, InvalidOperation
from datetime import date
from importlib.resources import files
import hashlib
import json
from pathlib import Path
from typing import Any

from specforge.approvals import validate_approval
from specforge.contracts import packaged_schema, validate
from specforge.context.common import ContextError, safe_repo_path
from specforge.discovery import analyze_discovery
from specforge.manifest import validate_manifest

ZERO = Decimal("0")
MONEY_QUANTUM = Decimal("0.00000001")
SCENARIOS = ("low", "base", "high")


def _default_zero_budget(data: Any, container_key: str, amount_key: str) -> tuple[Any, bool]:
    if not isinstance(data, dict) or not isinstance(data.get(container_key), dict) or amount_key in data[container_key]:
        return data, False
    result = dict(data)
    container = dict(data[container_key])
    container[amount_key] = "0"
    result[container_key] = container
    return result, True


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


def _catalog_digest(rates: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(rates, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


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
        storage_amounts = [storage[key] for key in ("artifact_gb_month", "cache_gb_month", "custom_image_gb_month")]
        if storage["evidence_state"] == "unknown" or any(amount is None for amount in storage_amounts):
            storage_usage_state = "unknown"
        elif any(Decimal(str(amount)) > ZERO for amount in storage_amounts):
            storage_usage_state = "known_positive"
        else:
            storage_usage_state = "known_zero"
        for key, sku in (("artifact_gb_month", "artifact-package-storage"), ("cache_gb_month", "actions-cache-storage"), ("custom_image_gb_month", "custom-image-storage")):
            amount = storage[key]
            rate_record = storage_rates.get(sku)
            rate = Decimal(rate_record["usd_per_gb_month"]) if rate_record else None
            if storage_usage_state == "unknown" or amount is None:
                storage_unknown.append(key)
                storage_rows.append({"usage_field": key, "gb_month": amount, "usd_per_gb_month": rate_record["usd_per_gb_month"] if rate_record else None, "gross_usd": None, "rate_evidence_id": rate_record["evidence_id"] if rate_record else None, "state": "unknown"})
            elif Decimal(str(amount)) == ZERO:
                storage_rows.append({"usage_field": key, "gb_month": amount, "usd_per_gb_month": rate_record["usd_per_gb_month"] if rate_record else None, "gross_usd": "0", "rate_evidence_id": rate_record["evidence_id"] if rate_record else None, "state": "known_zero_usage"})
            elif rate is None:
                storage_unknown.append(key)
                storage_rows.append({"usage_field": key, "gb_month": amount, "usd_per_gb_month": None, "gross_usd": None, "rate_evidence_id": None, "state": "unknown_billing_rate"})
            else:
                gross = Decimal(str(amount)) * rate
                storage_cost += gross
                storage_rows.append({"usage_field": key, "gb_month": amount, "usd_per_gb_month": rate_record["usd_per_gb_month"], "gross_usd": _money(gross), "rate_evidence_id": rate_record["evidence_id"], "state": storage["evidence_state"]})
        storage_cost_state = "unknown_usage" if storage_usage_state == "unknown" else "known_zero" if storage_usage_state == "known_zero" else "estimated" if not storage_unknown else "unknown_billing_rate"
        scenarios[scenario] = {"jobs": job_rows, "compute_minutes": total_minutes if not unknown else None, "compute_gross_usd": _money(compute_cost) if not unknown else None, "storage": storage_rows, "storage_usage_state": storage_usage_state, "storage_cost_state": storage_cost_state, "storage_positive_usage": storage_usage_state == "known_positive", "storage_gross_usd": _money(storage_cost) if not storage_unknown else "0" if storage_usage_state == "known_zero" else None, "gross_total_usd": _money(compute_cost + storage_cost) if not unknown and not storage_unknown else None, "unknown_jobs": unknown, "unknown_storage": storage_unknown}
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
        if data["budget"]["evidence_state"] in {"verified", "reported"} and not data["budget"]["evidence"]:
            errors.append("a declared budget state cannot be supported by an empty evidence list")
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
                if job["duration_state"] not in {"synthetic", "unknown"} and not job["evidence"]:
                    errors.append(f"{pipe_name}/{job['id']} known duration requires evidence")
        if data["shared_usage"]["evidence_state"] in {"verified", "reported", "estimated", "synthetic"} and not data["shared_usage"]["evidence"]:
            errors.append("a known shared-account usage state cannot have an empty evidence list")
        if any(Decimal(str(data["shared_usage"][key])) < ZERO for key in ("included_compute_usd", "other_repositories_usd", "project_other_usage_usd") if data["shared_usage"][key] is not None):
            errors.append("shared usage amounts cannot be negative")
        if Decimal(data["budget"]["additional_usd"] or "0") < ZERO:
            errors.append("additional budget cannot be negative")
    except (KeyError, TypeError, ValueError, InvalidOperation):
        errors.append("CI/CD plan contains malformed semantic values")
    return errors


def _account_overage(scenario: dict[str, Any], shared: dict[str, Any]) -> tuple[str | None, str, dict[str, Any]]:
    """Calculate compute-only overage; storage totals are propagated separately."""
    if scenario["compute_gross_usd"] is None:
        return None, "unknown_pipeline_compute", {}
    vals = [shared["included_compute_usd"], shared["other_repositories_usd"], shared["project_other_usage_usd"]]
    if shared["evidence_state"] not in {"verified", "reported", "estimated", "synthetic"} or not shared["evidence"] or any(value is None for value in vals):
        return None, "unknown_shared_entitlement_or_usage", {}
    unrelated = Decimal(shared["other_repositories_usd"])
    project_other = Decimal(shared["project_other_usage_usd"])
    pipeline = Decimal(scenario["compute_gross_usd"])
    allowance = Decimal(shared["included_compute_usd"])
    account_usage = unrelated + project_other + pipeline
    overflow = max(ZERO, account_usage - allowance)
    detail = {"pipeline_compute_gross_usd": _money(pipeline), "other_repositories_consumption_usd": _money(unrelated), "project_other_consumption_usd": _money(project_other), "shared_compute_allowance_usd": _money(allowance), "account_compute_usage_usd": _money(account_usage), "account_compute_overage_usd": _money(overflow)}
    state = "synthetic_scenario" if shared["evidence_state"] == "synthetic" else "estimated_from_supplied_shared_usage"
    return _money(overflow), state, detail


def _account_usage_validation(shared: dict[str, Any], evaluated_on: str, root: Path | None, simulation: bool) -> tuple[dict[str, Any], dict[str, Any]]:
    result = dict(shared)
    state = shared["evidence_state"]
    valid = state == "unknown"
    details: dict[str, Any] = {"declared_state": state, "effective_state": "unknown", "account_inspected": False}
    if state == "synthetic":
        valid = simulation and shared.get("observed_on") == evaluated_on and shared.get("validity") == "current_on_evaluation_date"
        details["effective_state"] = "synthetic_scenario" if valid else "unknown"
    elif state == "verified":
        reference = shared.get("account_evidence_reference")
        digest = shared.get("account_evidence_sha256")
        valid = bool(root and reference and digest and shared.get("observed_on") == evaluated_on and shared.get("validity") == "current_on_evaluation_date")
        if valid:
            try:
                path = safe_repo_path(root, reference, must_exist=True)
                valid = hashlib.sha256(path.read_bytes()).hexdigest() == digest
            except (ContextError, OSError):
                valid = False
        details.update({"effective_state": "integrity_checked_declaration" if valid else "unknown", "reference": reference, "sha256": digest, "observed_on": shared.get("observed_on"), "authenticity": "not_independently_authenticated", "account_inspected": False})
    elif state in {"reported", "estimated"}:
        valid = bool(shared.get("observed_on") == evaluated_on and shared.get("validity") == "current_on_evaluation_date")
        details["effective_state"] = "declared_estimate" if valid else "unknown"
    if not valid:
        result["evidence_state"] = "unknown"
        details["reason"] = "account quota and usage need current, scoped evidence; public pricing does not establish account entitlements"
    return result, details


def estimate_cicd(data: Any, *, root: Path | None = None) -> dict[str, Any]:
    """Estimate local scenarios. No remote CI or account service is invoked."""
    data, budget_defaulted = _default_zero_budget(data, "budget", "additional_usd")
    errors = _validate_cicd(data)
    if errors:
        return {"status": "INVALID", "errors": errors, "remote_execution_authorized": False, "authorization_granted": False, "execution_authorized": False}
    try:
        rates = _load_rates()
        rate_errors = _validate_rates(rates)
        if rate_errors:
            return {"status": "BLOCKED", "errors": ["canonical rate catalog invalid", *rate_errors], "remote_execution_authorized": False}
        catalog_digest = _catalog_digest(rates)
        rate_errors = ["rate catalog observation is later than evaluated_on"] if rates["observed_on"] > data["evaluated_on"] else []
        rate_fresh = rates["observed_on"] == data["evaluated_on"] and all(
            item["observed_on"] == data["evaluated_on"]
            for item in rates["evidence"] if item["validity"] == "revalidate_before_use"
        )
        rates_for_calculation = rates if rate_fresh else {"runner_rates": [], "storage_rates": []}
        simulation = bool(data.get("context", {}).get("simulation", False))
        shared_for_calculation, shared_validation = _account_usage_validation(data["shared_usage"], data["evaluated_on"], root, simulation)
        outputs: dict[str, Any] = {}
        for plan_name in ("baseline", "proposed"):
            outputs[plan_name] = _pipeline_cost(data[plan_name], rates_for_calculation)
            for scenario in SCENARIOS:
                account_overage, state, detail = _account_overage(outputs[plan_name][scenario], shared_for_calculation)
                outputs[plan_name][scenario]["account_cost"] = detail
                outputs[plan_name][scenario]["account_compute_overage_usd"] = account_overage
                outputs[plan_name][scenario]["account_compute_overage_state"] = state
                storage_state = outputs[plan_name][scenario]["storage_usage_state"]
                outputs[plan_name][scenario]["account_total_overage_usd"] = account_overage if storage_state == "known_zero" else None
                outputs[plan_name][scenario]["account_total_overage_state"] = state if storage_state == "known_zero" else "unknown_storage_entitlement_or_usage" if storage_state == "known_positive" else "unknown_storage_usage_or_entitlement"
        budget = data["budget"]
        budget_amount = Decimal(budget["additional_usd"] or "0")
        requested_amount = Decimal(budget.get("requested_additional_usd") if budget.get("requested_additional_usd") is not None else (budget["additional_usd"] or "0"))
        total_budget_amount = Decimal(budget.get("total_authorized_usd") or "0")
        approval_amount = max(budget_amount, requested_amount, total_budget_amount)
        approval_report = {"status": "NOT_REQUIRED_FOR_ZERO_BUDGET", "authenticity": "not_verified", "effective_permission": "not_verified"}
        if approval_amount > ZERO and not simulation:
            reference = budget.get("approval_reference")
            context = data.get("context") or {}
            if reference and root and context.get("project_id"):
                approval_report = validate_approval(
                    root, reference, expected_action="budget", project_id=context["project_id"],
                    required_role="product_owner", required_scope=(f"plan:{data['plan_id']}",),
                    expected_destination=budget.get("destination", "CI/CD"), expected_budget_usd=float(approval_amount),
                    as_of=f"{data['evaluated_on']}T23:59:59Z",
                )
            else:
                approval_report = {"status": "BLOCKED", "reason": "positive budget requires a scoped approval reference and project context", "authenticity": "not_verified", "effective_permission": "not_verified"}
        scenario_rows: dict[str, Any] = {}
        for scenario in SCENARIOS:
            baseline = outputs["baseline"][scenario]
            proposed = outputs["proposed"][scenario]
            compute_delta = _delta(proposed["account_compute_overage_usd"], baseline["account_compute_overage_usd"])
            total_delta = None if baseline["storage_usage_state"] != "known_zero" or proposed["storage_usage_state"] != "known_zero" else compute_delta
            budget_exceeded = requested_amount > budget_amount or (total_delta is not None and budget["additional_usd"] is not None and budget["evidence_state"] != "unknown" and Decimal(total_delta) > budget_amount)
            if approval_amount > ZERO and not simulation and approval_report.get("status") != "DECLARATION_VALID":
                budget_exceeded = True
            proposed["incremental_additional_usd"] = total_delta
            proposed["incremental_state"] = "unknown_storage_or_baseline" if total_delta is None else ("synthetic_scenario" if shared_for_calculation["evidence_state"] == "synthetic" else "estimated_baseline_comparison")
            proposed["budget_exceeded"] = budget_exceeded
            proposed["additional_budget_usd"] = budget.get("additional_usd")
            scenario_rows[scenario] = {
                "baseline_account_overage_usd": baseline["account_total_overage_usd"],
                "proposed_account_overage_usd": proposed["account_total_overage_usd"],
                "incremental_compute_overage_usd": compute_delta,
                "incremental_additional_usd": total_delta,
                "incremental_state": "unknown_storage_or_baseline" if total_delta is None else ("synthetic_scenario" if shared_for_calculation["evidence_state"] == "synthetic" else "estimated_baseline_comparison"),
                "incremental_budget_usd": budget.get("additional_usd"),
                "baseline_storage_usage_state": baseline["storage_usage_state"],
                "proposed_storage_usage_state": proposed["storage_usage_state"],
                "total_authorized_budget_usd": budget.get("total_authorized_usd"),
                "budget_exceeded": budget_exceeded,
                "account_already_over_total_budget": proposed["account_total_overage_usd"] is not None and budget.get("total_authorized_usd") is not None and Decimal(proposed["account_total_overage_usd"]) > Decimal(budget["total_authorized_usd"]),
            }
        if any(row["budget_exceeded"] for row in scenario_rows.values()) or any(row["account_already_over_total_budget"] for row in scenario_rows.values()):
            status = "BLOCKED"
        elif rate_errors or not rate_fresh or shared_for_calculation["evidence_state"] in {"unknown", "synthetic"} or (budget["evidence_state"] == "unknown" and (approval_amount > ZERO or not budget_defaulted)) or any(row["incremental_additional_usd"] is None for row in scenario_rows.values()):
            status = "NEEDS_REVIEW"
        else:
            status = "ESTIMATED"
        return {
            "status": status, "plan_id": data["plan_id"], "evaluated_on": data["evaluated_on"], "billing_period": data["billing_period"],
            "rate_catalog": {"id": rates["catalog_id"], "version": rates["schema_version"], "sha256": catalog_digest, "observed_on": rates["observed_on"], "fresh_for_evaluated_on": rate_fresh, "minute_rounding": rates["minute_rounding"], "evidence": rates["evidence"]},
            "shared_usage": {**data["shared_usage"], "evidence_validation": shared_validation}, "budget": {**budget, "budget_defaulted_to_zero": budget_defaulted, "requested_additional_usd": str(requested_amount), "declared_authorized_additional_usd": str(budget_amount), "approval": approval_report}, "context": data.get("context"), "scenarios": outputs, "comparison": scenario_rows,
            "remote_execution_authorized": False, "authorization_granted": False, "execution_authorized": False, "errors": rate_errors,
            "notes": [
                "Gross pipeline cost, other repository consumption, project consumption and the shared compute allowance are separate values.",
                "Incremental billing is the proposed account overage minus baseline account overage under identical supplied shared usage; existing consumption is not attributed to the change.",
                "An account can already exceed its allowance when the proposed change has zero or negative incremental cost.",
                "Storage account charges remain UNKNOWN when entitlement or shared storage usage is not verified.",
                "A dated rate snapshot is usable as current only on its observation date; public prices do not establish a specific account entitlement."
            ]
        }
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError, InvalidOperation) as exc:
        return {"status": "BLOCKED", "errors": ["local estimate could not be completed", type(exc).__name__], "remote_execution_authorized": False, "authorization_granted": False, "execution_authorized": False}

def _normalized_controls(values: list[str]) -> set[str]:
    aliases = {"unit": "unit-test", "unit-tests": "unit-test", "integration": "integration-test", "integration-tests": "integration-test", "security": "security-scan"}
    return {aliases.get(value.strip().lower(), value.strip().lower()) for value in values}


def _project_projection_check(data: dict[str, Any], context: dict[str, Any], root: Path | None) -> dict[str, Any]:
    """Bind the explicit CI context projection to current, canonical project inputs."""
    evidence: dict[str, Any] = {"projection_reference": context.get("projection_reference"), "projection_sha256": context.get("projection_sha256")}
    try:
        if root is None:
            raise ContextError("repository root is required to resolve project context references")
        projection_path = safe_repo_path(root, context["projection_reference"], must_exist=True)
        projection_raw = projection_path.read_bytes()
        observed_digest = hashlib.sha256(projection_raw).hexdigest()
        evidence["observed_projection_sha256"] = observed_digest
        if observed_digest != context["projection_sha256"]:
            raise ContextError("projection digest does not match its declared SHA-256")
        projection = json.loads(projection_raw.decode("utf-8"))
        if not isinstance(projection, dict) or projection.get("schema_version") != "1.0.0":
            raise ContextError("projection must be a JSON object using schema_version 1.0.0")
        expected_projection_keys = {"schema_version", "project", "activity", "sensitive_activities", "sources", "sensitive_activities_source"}
        if set(projection) != expected_projection_keys:
            raise ContextError("projection fields do not match the bounded context projection contract")
        project = projection.get("project")
        if not isinstance(project, dict):
            raise ContextError("projection project identity is missing")
        evaluated = {"id": context["project_id"], "type": context["project_type"], "maturity": context["maturity"], "risk": context["risk"]}
        if project != evaluated:
            raise ContextError("projection project identity/type/maturity/risk contradicts CI evaluation inputs")
        if projection.get("activity") != context["activity"] or projection.get("sensitive_activities") != context["sensitive_activities"]:
            raise ContextError("projection activity or sensitive activities contradict CI evaluation inputs")
        sources = projection.get("sources")
        if not isinstance(sources, dict):
            raise ContextError("projection must bind source documents by repository-relative reference and digest")
        expected_source_kinds = {kind for kind, key in (("discovery", "discovery_reference"), ("manifest", "manifest_reference")) if context.get(key)}
        if set(sources) != expected_source_kinds:
            raise ContextError("projection source set does not match the canonical references declared for evaluation")
        source_records: dict[str, tuple[str, dict[str, Any]]] = {}
        for kind, reference_key in (("discovery", "discovery_reference"), ("manifest", "manifest_reference")):
            reference = context.get(reference_key)
            if not reference:
                continue
            source_record = sources.get(kind)
            if not isinstance(source_record, dict) or source_record.get("reference") != reference:
                raise ContextError(f"projection does not bind the declared {kind} reference")
            source_path = safe_repo_path(root, reference, must_exist=True)
            source_raw = source_path.read_bytes()
            source_digest = hashlib.sha256(source_raw).hexdigest()
            if source_record.get("sha256") != source_digest:
                raise ContextError(f"referenced {kind} document digest is inconsistent or stale")
            source_document = json.loads(source_raw.decode("utf-8"))
            if not isinstance(source_document, dict):
                raise ContextError(f"referenced {kind} document is not a JSON object")
            source_records[kind] = (source_digest, source_document)
            evidence[kind] = {"reference": reference, "sha256": source_digest}
            if kind == "discovery":
                discovered = source_document.get("project", {})
                report = analyze_discovery(source_document)
                if report["status"] == "INVALID":
                    raise ContextError("Discovery input failed the canonical Sprint 003 validator")
                canonical = {"id": discovered.get("id"), "type": discovered.get("type"), "maturity": discovered.get("maturity"), "risk": discovered.get("risk_classification")}
            else:
                report = validate_manifest(root, source_document, as_of=f"{data['evaluated_on']}T23:59:59Z")
                if report["status"] != "VALID":
                    raise ContextError("Project Manifest input failed the canonical Sprint 003 validator")
                declared = source_document["project"]
                canonical = {"id": declared["id"], "type": declared["type"], "maturity": declared["maturity"], "risk": declared["risk_classification"]}
            for field, value in canonical.items():
                if value is None:
                    raise ContextError(f"canonical {kind} source lacks required project {field}")
                if value != evaluated[field]:
                    if field == "risk":
                        raise ContextError("project risk classification contradicts or lowers the canonical source")
                    raise ContextError(f"project {field} contradicts the canonical {kind} source")
        if not source_records:
            raise ContextError("at least one canonical Discovery or Manifest reference is required")
        sensitive_source = projection.get("sensitive_activities_source")
        if not isinstance(sensitive_source, dict) or sensitive_source.get("reference") not in {context.get("discovery_reference"), context.get("manifest_reference")}:
            raise ContextError("sensitive activity classification lacks a canonical source reference")
        source_kind = "discovery" if sensitive_source["reference"] == context.get("discovery_reference") else "manifest"
        source_record = sources.get(source_kind, {})
        if sensitive_source.get("sha256") != source_record.get("sha256"):
            raise ContextError("sensitive activity classification is not bound to the current canonical source digest")
        reviewed_on = sensitive_source.get("reviewed_on")
        try:
            reviewed_date = date.fromisoformat(reviewed_on) if isinstance(reviewed_on, str) else None
            evaluated_date = date.fromisoformat(data["evaluated_on"])
        except ValueError:
            reviewed_date = None
            evaluated_date = date.min
        if reviewed_date is None or reviewed_date > evaluated_date:
            raise ContextError("sensitive activity classification date is missing or later than evaluated_on")
        evidence["sensitive_activities_source"] = sensitive_source
        return {"requirement": "project-context-projection", "reason": "projection identity and source digests match validated Discovery/Manifest inputs; sensitive-activity classification remains a digest-bound declaration", "evidence": evidence, "applicability": "required", "state": "NEEDS_REVIEW", "recovery": "independently review the digest-bound activity classification; local hashes do not authenticate its author or permissions"}
    except (ContextError, OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        evidence["validation_error"] = str(exc)
        return {"requirement": "project-context-projection", "reason": "project context projection or canonical source linkage failed validation", "evidence": evidence, "applicability": "required", "state": "BLOCKED", "recovery": "correct the source references/projection and rerun canonical Discovery/Manifest validation"}


def _ci_requirements(data: dict[str, Any], root: Path | None) -> tuple[list[dict[str, Any]], bool]:
    context = data.get("context")
    if not context:
        return ([{"requirement": "project-risk-context", "reason": "project maturity/risk/sensitive activity and control projection are absent", "evidence": [], "applicability": "unknown", "state": "NEEDS_REVIEW", "recovery": "supply the bounded Discovery/Manifest projection and controls"}], False)
    projection_row = None
    if context.get("simulation") and str(context.get("project_id", "")).startswith("synthetic-"):
        projection_state = "SATISFIED"
    elif context.get("simulation"):
        projection_row = {"requirement": "project-context-projection", "reason": "simulation cannot bypass project-context checks for a non-synthetic project identity", "evidence": {"project_id": context.get("project_id"), "simulation": True}, "applicability": "required", "state": "BLOCKED", "recovery": "use an explicitly synthetic project identifier for fixtures or provide digest-bound canonical project references"}
        projection_state = "BLOCKED"
    elif context.get("discovery_reference") or context.get("manifest_reference"):
        projection_row = _project_projection_check(data, context, root)
        projection_state = projection_row["state"]
    else:
        projection_state = "BLOCKED"
    sensitive = set(context["sensitive_activities"])
    minimum: set[str] = set()
    if context["activity"] == "implementation":
        minimum.add("unit-test")
    if context["maturity"] in {"production", "maintenance"} and context["activity"] in {"deployment", "publication"}:
        minimum.add("security-scan")
    if context["risk"] in {"high", "critical"} or sensitive.intersection({"authentication", "authorization", "payments", "migrations", "sensitive_data", "security"}):
        minimum.add("security-scan")
    if sensitive.intersection({"payments", "migrations", "sensitive_data"}):
        minimum.add("integration-test")
    baseline_local = _normalized_controls(context["baseline_local_controls"])
    proposed_local = _normalized_controls(context["proposed_local_controls"])
    baseline_remote = _normalized_controls([gate for job in data["baseline"]["jobs"] for gate in job["security_gates"]])
    proposed_remote = _normalized_controls([gate for job in data["proposed"]["jobs"] for gate in job["security_gates"]])
    baseline = baseline_local | baseline_remote
    proposed = proposed_local | proposed_remote
    rows: list[dict[str, Any]] = []
    blocked = False
    if projection_row is not None:
        rows.append(projection_row)
        blocked |= projection_state == "BLOCKED"
    elif projection_state == "BLOCKED":
        rows.append({"requirement": "project-context-projection", "reason": "Discovery/Manifest context must be linked by a confined repository-relative reference and matching digest", "evidence": {"discovery_reference": context.get("discovery_reference"), "manifest_reference": context.get("manifest_reference"), "projection_reference": context.get("projection_reference"), "projection_sha256": context.get("projection_sha256")}, "applicability": "required", "state": "BLOCKED", "recovery": "provide a digest-bound, confined context projection and re-evaluate"})
    for control in sorted(minimum):
        base_has, proposed_has = control in baseline, control in proposed
        state = "SATISFIED" if proposed_has else "BLOCKED"
        recovery = "add a local control or a CI gate with equivalent evidence" if not proposed_has else "record the baseline gap and verify the new control is active" if not base_has else None
        rows.append({"requirement": control, "reason": "deterministic minimum from declared activity/maturity/risk/sensitive activities", "evidence": {"baseline_controls": sorted(baseline), "proposed_controls": sorted(proposed)}, "applicability": "required", "baseline_state": "PRESENT" if base_has else "MISSING", "baseline_satisfied_by": (["local"] if control in baseline_local else []) + (["remote"] if control in baseline_remote else []), "satisfied_by": (["local"] if control in proposed_local else []) + (["remote"] if control in proposed_remote else []), "state": state, "recovery": recovery})
        blocked |= not proposed_has
    for control in sorted(baseline - proposed):
        rows.append({"requirement": f"preserve:{control}", "reason": "a baseline quality/security control was removed", "evidence": {"baseline": sorted(baseline), "proposed": sorted(proposed)}, "applicability": "required", "baseline_state": "PRESENT", "state": "BLOCKED", "recovery": "restore the control or provide a reviewed equivalent"})
        blocked = True
    for protection in sorted(set(context["baseline_protections"]) - set(context["proposed_protections"])):
        rows.append({"requirement": f"protection:{protection}", "reason": "a declared baseline protection was reduced", "evidence": {"baseline": context["baseline_protections"], "proposed": context["proposed_protections"]}, "applicability": "required", "baseline_state": "PRESENT", "state": "BLOCKED", "recovery": "restore protection or provide explicit scoped review"})
        blocked = True
    if context["impact_state"] == "unknown":
        rows.append({"requirement": "change-impact", "reason": "impact was not established", "evidence": [], "applicability": "conditional", "state": "NEEDS_REVIEW", "recovery": "inspect affected behavior and identify applicable gates"})
    scopes = {"none": 0, "development": 1, "staging": 2, "production": 3, "multiple": 4}
    base_scope = max((job["deployment_scope"] for job in data["baseline"]["jobs"]), key=lambda value: scopes.get(value, 5), default="none")
    proposed_scope = max((job["deployment_scope"] for job in data["proposed"]["jobs"]), key=lambda value: scopes.get(value, 5), default="none")
    if base_scope == "unknown" or proposed_scope == "unknown":
        rows.append({"requirement": "deployment-scope", "reason": "deployment impact is unknown", "evidence": {"baseline": base_scope, "proposed": proposed_scope}, "applicability": "conditional", "state": "NEEDS_REVIEW", "recovery": "identify exact deployment environments"})
    elif scopes.get(proposed_scope, 5) > scopes.get(base_scope, 0):
        reference = context.get("deployment_approval_reference")
        approval = None
        if reference and root:
            approval = validate_approval(root, reference, expected_action="deployment", project_id=context["project_id"], required_role="product_owner", required_scope=(f"deployment:{proposed_scope}",), expected_destination=proposed_scope, as_of=f"{data['evaluated_on']}T23:59:59Z")
        valid = bool(approval and approval["status"] == "DECLARATION_VALID")
        rows.append({"requirement": "deployment-scope-expansion", "reason": "proposed deployment expands the baseline scope", "evidence": {"declaration": approval or {"baseline": base_scope, "proposed": proposed_scope, "approval_reference": reference}, "authenticity": "not_verified", "effective_permissions": "not_verified"}, "applicability": "required", "state": "NEEDS_REVIEW" if valid else "BLOCKED", "recovery": "independently verify Product Owner approval authenticity and effective platform permissions"})
        blocked |= not valid
    # Repeated jobs with identical execution characteristics are flagged for review.
    fingerprints: dict[tuple[Any, ...], str] = {}
    for job in data["proposed"]["jobs"]:
        key = (job["runner_sku"], job["minutes_per_run"], tuple(sorted(job["runs"].items())), tuple(sorted(job["triggers"])))
        if key in fingerprints and job["cancels_redundant"] is False:
            rows.append({"requirement": "duplicate-execution", "reason": "proposed jobs have identical runner, frequency and duration without cancellation", "evidence": {"jobs": [fingerprints[key], job["id"]]}, "applicability": "conditional", "state": "NEEDS_REVIEW", "recovery": "consolidate the plan or enable redundant-run cancellation where valid"})
        fingerprints[key] = job["id"]
    return rows, blocked


def audit_cicd(data: Any, *, root: Path | None = None) -> dict[str, Any]:
    estimate = estimate_cicd(data, root=root)
    if estimate["status"] == "INVALID" or (estimate["status"] == "BLOCKED" and "scenarios" not in estimate):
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
    if data["baseline"]["storage"] != data["proposed"]["storage"]:
        changes.append({"job_id": None, "change": "pipeline_storage_modified", "fields": {key: {"baseline": data["baseline"]["storage"][key], "proposed": data["proposed"]["storage"][key]} for key in data["baseline"]["storage"] if data["baseline"]["storage"][key] != data["proposed"]["storage"][key]}})
    policy_rows, policy_blocked = _ci_requirements(data, root)
    statuses = {estimate["status"], *(row["state"] for row in policy_rows)}
    if policy_blocked or "BLOCKED" in statuses or any(item.get("security_gate_change") == "removed" for item in changes):
        status = "BLOCKED"
    elif "NEEDS_REVIEW" in statuses or estimate["status"] == "NEEDS_REVIEW":
        status = "NEEDS_REVIEW"
    else:
        status = estimate["status"]
    return {**estimate, "status": status, "changes": changes, "policy_requirements": policy_rows, "cost_delta_by_scenario_usd": {s: estimate["comparison"][s]["incremental_additional_usd"] for s in SCENARIOS}, "remote_execution_authorized": False, "authorization_granted": False, "execution_authorized": False}

def _delta(proposed: str | None, baseline: str | None) -> str | None:
    if proposed is None or baseline is None:
        return None
    return _money(Decimal(proposed) - Decimal(baseline))


def _ai_metered_estimate(consumption: dict[str, Any], evaluated_on: str, root: Path | None, simulation: bool) -> dict[str, Any]:
    rows = []
    totals: dict[str, dict[str, Decimal]] = {scenario: {} for scenario in SCENARIOS}
    unknown: dict[str, list[str]] = {scenario: [] for scenario in SCENARIOS}
    for index, charge in enumerate(consumption.get("metered_charges", [])):
        quantity = Decimal(charge["quantity"])
        rate = Decimal(charge["rate"]) if charge["rate"] is not None else None
        scenario = charge["scenario"]
        date_ok = bool(charge["observed_on"]) and charge["observed_on"] <= evaluated_on
        valid_today = charge["validity"] in {"current_on_evaluation_date", "revalidate_before_use"} and charge["observed_on"] == evaluated_on
        integrity_ok = False
        if charge["evidence_state"] == "synthetic":
            integrity_ok = simulation
        elif charge["evidence_state"] == "verified" and root and charge.get("evidence_reference") and charge.get("evidence_sha256"):
            try:
                evidence_path = safe_repo_path(root, charge["evidence_reference"], must_exist=True)
                integrity_ok = hashlib.sha256(evidence_path.read_bytes()).hexdigest() == charge["evidence_sha256"]
            except (ContextError, OSError):
                integrity_ok = False
        known = integrity_ok and charge["evidence_state"] in {"verified", "synthetic"} and rate is not None and bool(charge["source"]) and date_ok and valid_today
        cost = quantity * rate if known and rate is not None else None
        if cost is None:
            unknown[scenario].append(f"charge[{index}]")
        else:
            totals[scenario][charge["currency"]] = totals[scenario].get(charge["currency"], ZERO) + cost
        rows.append({**charge, "cost_estimate": _money(cost) if cost is not None else None, "current_for_evaluated_on": valid_today, "evidence_integrity_verified": integrity_ok and charge["evidence_state"] == "verified", "state": "synthetic_estimate" if cost is not None and charge["evidence_state"] == "synthetic" else "verified_estimate" if cost is not None else "unknown"})
    selected = consumption.get("metered_scenario", "base")
    scenario_states = {scenario: "unknown" if unknown[scenario] else "estimated" if totals[scenario] else "not_provided" for scenario in SCENARIOS}
    known_subtotals = {scenario: {currency: _money(value) for currency, value in sorted(amounts.items())} for scenario, amounts in totals.items()}
    scenario_totals = {scenario: (known_subtotals[scenario] if totals[scenario] and not unknown[scenario] else None) for scenario in SCENARIOS}
    selected_total = scenario_totals[selected]
    return {"charges": rows, "scenario_totals_by_currency": scenario_totals, "known_subtotals_by_currency": known_subtotals, "scenario_states": scenario_states, "unknown_charges_by_scenario": unknown, "selected_scenario": selected, "total_by_currency": selected_total, "state": "estimated" if selected_total is not None else "unknown", "unknown_charges": unknown[selected], "formula": "Decimal(quantity × rate), grouped by declared scenario and currency; no cross-currency conversion"}

def _verified_host_levels(model: dict[str, Any], evaluated_on: str, root: Path | None, simulation: bool) -> tuple[list[str], list[dict[str, Any]]]:
    levels: set[str] = set()
    checks = []
    for item in model.get("capability_observations", []):
        valid = item["observed_on"] == evaluated_on and item["validity"] == "current_on_evaluation_date" and bool(item["source"])
        evidence_state = item["state"]
        if evidence_state == "synthetic":
            valid = valid and simulation
        elif evidence_state == "verified":
            valid = valid and root is not None and bool(item["sha256"])
            if valid:
                try:
                    path = safe_repo_path(root, item["reference"], must_exist=True)
                    valid = hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]
                except (ContextError, OSError):
                    valid = False
        else:
            valid = False
        if valid:
            levels.update(item["effort_levels"])
        result_state = "synthetic_fixture_simulation" if valid and evidence_state == "synthetic" else "verified_for_local_integrity" if valid else "unverified_or_stale"
        checks.append({"reference": item["reference"], "state": result_state, "authenticity": "not_independently_authenticated"})
    return sorted(set(model["host_verified_effort_levels"]) & levels), checks


def _quota_evidence_valid(consumption: dict[str, Any], evaluated_on: str, root: Path | None) -> tuple[bool, dict[str, Any]]:
    if consumption["quota_state"] == "unknown":
        return False, {"declared_state": "unknown", "effective_state": "unknown", "reason": "host did not expose a quota observation"}
    observed = consumption.get("quota_observed_on")
    reference = consumption.get("quota_evidence_reference")
    digest = consumption.get("quota_evidence_sha256")
    valid = consumption["quota_state"] == "verified" and observed == evaluated_on and bool(reference and digest and root)
    if valid:
        try:
            path = safe_repo_path(root, reference, must_exist=True)
            valid = hashlib.sha256(path.read_bytes()).hexdigest() == digest
        except (ContextError, OSError):
            valid = False
    return valid, {"declared_state": consumption["quota_state"], "effective_state": "verified_for_local_integrity" if valid else "unknown", "observed_on": observed, "reference": reference, "authenticity": "not_independently_authenticated"}


def plan_ai(data: Any, *, root: Path | None = None) -> dict[str, Any]:
    data, budget_defaulted = _default_zero_budget(data, "consumption", "additional_budget_usd")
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
        if consumption["budget_evidence_state"] in {"verified", "reported"} and not consumption["budget_evidence"]:
            return {"status": "INVALID", "errors": ["a declared budget state cannot be supported by an empty evidence list"], "execution_authorized": False}
        if consumption["quota_state"] in {"verified", "reported"} and not consumption["quota_evidence"]:
            return {"status": "INVALID", "errors": ["a declared quota state cannot be supported by an empty evidence list"], "execution_authorized": False}
        if consumption["metered_rate_usd"] is not None and not consumption.get("metered_charges"):
            return {"status": "INVALID", "errors": ["a flat metered rate is ambiguous without unit, quantity, scenario, date and evidence"], "execution_authorized": False}
        risk = data["task"]["risk"]
        complexity = data["task"]["complexity"]
        minimum = "high" if risk in {"high", "critical"} or complexity in {"high", "very_high"} else "medium" if risk == "moderate" or complexity == "moderate" else "low"
        model = data["model"]
        requested = model["requested_effort"]
        if model["capability_state"] == "verified" and not model["capability_evidence"]:
            return {"status": "INVALID", "errors": ["verified host capability requires at least one declared evidence reference"], "execution_authorized": False}
        simulation = bool(consumption.get("simulation", False))
        available, capability_checks = _verified_host_levels(model, data["evaluated_on"], root, simulation)
        quota_verified, quota_report = _quota_evidence_valid(consumption, data["evaluated_on"], root)
        if model["capability_state"] != "verified" or not model["capability_evidence"]:
            available = []
        rank = {"low": 0, "medium": 1, "high": 2, "highest": 3}
        effort_supported = requested != "unknown" and requested in available
        effort_sufficient = effort_supported and rank[requested] >= rank[minimum]
        effort_state = "synthetic" if effort_supported and simulation and any(item["state"] == "synthetic_fixture_simulation" for item in capability_checks) else "verified" if effort_supported else "unverified"
        recommended = requested if effort_sufficient else None
        metered = _ai_metered_estimate(consumption, data["evaluated_on"], root, simulation)
        approval = {"status": "NOT_REQUIRED_FOR_ZERO_BUDGET", "authenticity": "not_verified", "effective_permission": "not_verified"}
        budget_value = consumption["additional_budget_usd"]
        budget_unknown = budget_value is None or consumption["budget_evidence_state"] == "unknown"
        authorized_amount = Decimal("0") if budget_defaulted and not budget_unknown else Decimal(budget_value) if budget_value is not None else None
        if authorized_amount is None:
            authorized_amount_for_checks = ZERO
        else:
            authorized_amount_for_checks = authorized_amount
        if authorized_amount_for_checks > ZERO and not simulation:
            reference = consumption.get("approval_reference")
            project_id = consumption.get("project_id")
            if reference and project_id and root:
                approval = validate_approval(root, reference, expected_action="ai-consumption", project_id=project_id, required_role="product_owner", required_scope=(f"plan:{data['plan_id']}",), expected_destination=consumption.get("destination", data["task"]["destination"]), expected_budget_usd=float(authorized_amount_for_checks), as_of=f"{data['evaluated_on']}T23:59:59Z")
            else:
                approval = {"status": "BLOCKED", "reason": "positive project budget requires a scoped Product Owner approval reference", "authenticity": "not_verified", "effective_permission": "not_verified"}
        requested_amount = Decimal(consumption.get("requested_additional_usd") or "0")
        scenario_budget: dict[str, dict[str, Any]] = {}
        scenario_states: list[str] = []
        applicable_scenarios = [scenario for scenario in SCENARIOS if metered["scenario_states"][scenario] != "not_provided"]
        if consumption["mode"] == "metered" and not applicable_scenarios:
            applicable_scenarios = [metered["selected_scenario"]]
        for scenario in applicable_scenarios:
            amounts = {currency: Decimal(value) for currency, value in metered["known_subtotals_by_currency"][scenario].items()}
            known_usd = amounts.get("USD", ZERO)
            positive_foreign = {currency: _money(value) for currency, value in amounts.items() if currency != "USD" and value > ZERO}
            exceeds = not budget_unknown and (known_usd > authorized_amount_for_checks or bool(positive_foreign and authorized_amount_for_checks == ZERO))
            unknown_charges = metered["unknown_charges_by_scenario"][scenario]
            scenario_unknown = metered["scenario_states"][scenario] in {"unknown", "not_provided"}
            if exceeds:
                state = "BLOCKED"
            elif budget_unknown or scenario_unknown or positive_foreign:
                state = "NEEDS_REVIEW"
            else:
                state = "WITHIN_DECLARED_BUDGET"
            scenario_states.append(state)
            scenario_budget[scenario] = {"state": state, "known_usd_subtotal": _money(known_usd), "known_non_usd_subtotals": positive_foreign, "currency_conversion": "not_performed", "unknown_charges": unknown_charges, "declared_budget_usd": _money(authorized_amount_for_checks) if not budget_unknown else None}
        if budget_unknown and requested_amount > ZERO:
            budget_state, budget_reason = "BLOCKED", "positive spend request cannot be evaluated against an unknown or unverified budget"
        elif not budget_unknown and requested_amount > authorized_amount_for_checks:
            budget_state, budget_reason = "BLOCKED", "requested amount exceeds the declared authorized budget"
        elif not budget_unknown and authorized_amount_for_checks > ZERO and not simulation and approval.get("status") != "DECLARATION_VALID":
            budget_state, budget_reason = "BLOCKED", "positive project budget lacks valid scoped approval evidence"
        elif "BLOCKED" in scenario_states:
            budget_state, budget_reason = "BLOCKED", "at least one applicable metered scenario has known spend beyond the declared USD budget"
        elif budget_unknown or "NEEDS_REVIEW" in scenario_states or (consumption["mode"] == "metered" and metered["scenario_states"][metered["selected_scenario"]] == "not_provided"):
            budget_state, budget_reason = "NEEDS_REVIEW", "one or more applicable scenarios have unknown budget/charges, a missing selected scenario, or non-USD spend without a verified conversion"
        else:
            budget_state, budget_reason = "OK", None
        if budget_state == "BLOCKED":
            status, reason = "BLOCKED", budget_reason
        elif budget_state == "NEEDS_REVIEW":
            status, reason = "NEEDS_REVIEW", budget_reason
        elif consumption["mode"] in {"credit", "seat", "unknown"}:
            status, reason = "NEEDS_REVIEW", "consumption capacity is unknown or not verified for this task; no remaining balance is inferred"
        elif consumption["quota_state"] != "unknown" and not quota_verified:
            status, reason = "NEEDS_REVIEW", "quota declaration lacks a current digest-bound account observation; no balance is inferred"
        elif consumption["mode"] == "included" and not consumption["included_manual_work_authorized"]:
            status, reason = "BLOCKED", "included manual work is not explicitly authorized in this plan"
        elif requested == "unknown" or not effort_sufficient:
            status, reason = "NEEDS_REVIEW", "host-available effort is not verified at the task's minimum risk level; no alternative model or effort is selected"
        elif consumption["mode"] == "included" and consumption["quota_state"] == "unknown" and not consumption["included_manual_work_authorized"]:
            status, reason = "NEEDS_REVIEW", "quota is unknown; planning does not infer remaining balance"
        elif consumption["mode"] == "metered":
            status, reason = "PLANNED", "local cost estimate is reproducible; planning does not execute calls or authorize execution"
        else:
            status, reason = "PLANNED", "bounded provider-neutral plan; no runtime or quota enforcement is performed"
        return {
            "status": status, "plan_id": data["plan_id"], "evaluated_on": data["evaluated_on"], "task": data["task"],
            "model": {"requested_identifier": model["requested_identifier"], "requested_effort": requested, "required_effort": minimum, "minimum_effort_for_declared_risk": minimum, "available_effort_levels": available, "recommended_effort": recommended, "recommended_effort_if_host_supports_it": recommended, "host_verified_effort_levels": available, "capability_state": model["capability_state"], "effective_capability_state": "synthetic_simulation" if available and simulation and any(item["state"] == "synthetic_fixture_simulation" for item in capability_checks) else "verified_for_local_integrity" if available else "unknown", "capability_evidence": model["capability_evidence"], "capability_observations": model.get("capability_observations", []), "capability_checks": capability_checks, "effort_state": effort_state},
            "consumption": consumption, "quota_assessment": quota_report, "metered_estimate": metered, "limits": limits,
            "iteration_semantics": "maximum_iterations includes retries; retries count against the total limit; maximum_retries is capped at two",
            "reason": reason, "budget_result": {"state": budget_state, "budget_defaulted_to_zero": budget_defaulted, "budget_evidence_state": consumption["budget_evidence_state"], "budget_effective_state": "unknown" if budget_unknown else "defaulted_zero_policy" if budget_defaulted else "declared_amount_unverified" if consumption["budget_evidence_state"] != "verified" else "declared_amount_integrity_not_independently_authenticated", "requested_additional_usd": str(requested_amount), "declared_authorized_additional_usd": _money(authorized_amount) if authorized_amount is not None else None, "scenario_assessments": scenario_budget, "approval": approval, "authorization_granted": False},
            "preconditions": [{"declaration": value, "verification_state": "not_verified_by_planner"} for value in data["preconditions"]],
            "escalation": data["escalation"], "stop_conditions": data["stop_conditions"], "context_references": data["context_references"], "checkpoint_policy": data["checkpoint_policy"],
            "approval_granted": False, "execution_authorized": False, "external_effect_performed": False, "simulation": simulation, "warnings": ["Synthetic input and capability evidence are not evidence for real host availability."] if simulation else ["Evidence bytes may be digest-checked locally; source authenticity and live host/account capabilities are not independently authenticated."]
        }
    except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
        return {"status": "INVALID", "errors": ["AI plan contains malformed semantic values", type(exc).__name__], "execution_authorized": False}
