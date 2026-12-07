"""Minimal deterministic command-line interface."""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import math
import re
from pathlib import Path
import sys
from typing import Any

from specforge import __version__
from specforge.contracts import packaged_schema, read_json, validate
from specforge.approval_engine import inspect_permission, subject_digest, verify_approval_v2
from specforge.context.audit import audit_context, restore_context
from specforge.context.common import ContextError, safe_repo_path
from specforge.context.handoff import create_handoff
from specforge.context.store import ContextStore, UnverifiedLegacyHandoffError, prepare_checkpoint
from specforge.discovery import analyze_discovery
from specforge.advisors import evaluate_advice
from specforge.governance import audit_cicd, estimate_cicd, plan_ai
from specforge.git.inspector import GitInspectionError, GitInspector
from specforge.manifest import validate_manifest
from specforge.readiness import _effective_controls, evaluate_readiness
from specforge.spec_engine import audit_traceability, validate_spec_records
from specforge.sprint_engine import derive_states, next_available, preview_transition, validate_sprint_plan
from specforge.evidence import validate_evidence_record, validate_review_record
from specforge.progress import calculate_progress
from specforge.record_store import RecordStore
from specforge.interop import (
    adapter_audit, adapter_plan, describe_agent, evaluate_mcp, list_mcp,
    list_skills, mcp_plan, recommend_skills, validate_skills,
)
from specforge.bootstrap import _inventory_external_starter, apply_bootstrap_plan, create_bootstrap_plan, validate_bootstrap_plan
from specforge.bootstrap_catalogs import list_bootstrap_catalogs, load_bootstrap_catalogs, validate_bootstrap_catalogs
from specforge.context.common import ensure_directory, write_immutable, canonical_json


EXIT_OK = 0
EXIT_NEEDS_REVIEW = 3
EXIT_STALE = 4
EXIT_BLOCKED = 5
EXIT_OPERATION_FAILED = 6


def _add_json(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--json", action="store_true", help="emit structured JSON")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="specforge", description="Local context recovery, technical evaluation and explicit persistence")
    parser.add_argument("--version", action="version", version=f"specforge {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    context = commands.add_parser("context", help="inspect current context state")
    context_commands = context.add_subparsers(dest="context_command", required=True)
    status = context_commands.add_parser("status", help="show Git and current checkpoint state without changing files")
    _add_json(status)

    checkpoint = commands.add_parser("checkpoint", help="validate and save one immutable checkpoint")
    checkpoint.add_argument("--input", required=True, help="checkpoint seed JSON file, or - for stdin")
    _add_json(checkpoint)

    restore = commands.add_parser("restore", help="recover a checkpoint report without changing files")
    restore.add_argument("--id", help="historical checkpoint ID; defaults to current")
    _add_json(restore)

    handoff = commands.add_parser("handoff", help="create or inspect an explicit agent-neutral handoff")
    handoff_commands = handoff.add_subparsers(dest="handoff_command", required=True)
    handoff_create = handoff_commands.add_parser("create", help="create an immutable handoff from a valid checkpoint")
    handoff_create.add_argument("--input", required=True, help="handoff seed JSON file, or - for stdin")
    _add_json(handoff_create)
    handoff_show = handoff_commands.add_parser("show", help="validate and display a saved handoff")
    handoff_show.add_argument("id", help="handoff identifier")
    _add_json(handoff_show)

    audit = commands.add_parser("context-audit", help="audit pointer, checkpoint, Git and linked evidence")
    audit.add_argument("--id", help="audit a historical checkpoint instead of current")
    _add_json(audit)

    discover = commands.add_parser("discover", help="validate a partial Discovery brief and list missing inputs")
    discover.add_argument("--input", required=True, help="Discovery JSON file")
    discover.add_argument("--profile", help="optional readiness profile JSON file")
    _add_json(discover)

    manifest = commands.add_parser("manifest", help="validate the canonical Project Manifest")
    manifest_commands = manifest.add_subparsers(dest="manifest_command", required=True)
    manifest_validate = manifest_commands.add_parser("validate", help="validate manifest structure and local references")
    manifest_validate.add_argument("--input", required=True, help="manifest JSON file")
    manifest_validate.add_argument("--as-of", help="RFC 3339 timestamp for expiry checks; defaults to current UTC")
    _add_json(manifest_validate)

    spec = commands.add_parser("spec", help="validate requirements and specifications")
    spec_commands = spec.add_subparsers(dest="spec_command", required=True)
    spec_validate = spec_commands.add_parser("validate")
    spec_validate.add_argument("--input", required=True, help="spec records plus canonical acceptance catalog")
    _add_json(spec_validate)

    trace = commands.add_parser("trace", help="audit explicit requirement-to-review relationships")
    trace_commands = trace.add_subparsers(dest="trace_command", required=True)
    trace_audit = trace_commands.add_parser("audit")
    trace_audit.add_argument("--input", required=True, help="evaluation bundle JSON")
    _add_json(trace_audit)

    sprint = commands.add_parser("sprint", help="validate and inspect sprint scope and transitions")
    sprint_commands = sprint.add_subparsers(dest="sprint_command", required=True)
    for operation in ("validate", "status", "next", "transition"):
        sub = sprint_commands.add_parser(operation)
        sub.add_argument("--input", required=True, help="sprint plan or evaluation bundle JSON")
        if operation == "transition":
            sub.add_argument("--apply", action="store_true", help="append the validated event locally; default is preview")
        _add_json(sub)

    evidence = commands.add_parser("evidence", help="validate digest-bound evidence and independent reviews")
    evidence_commands = evidence.add_subparsers(dest="evidence_command", required=True)
    evidence_validate = evidence_commands.add_parser("validate")
    evidence_validate.add_argument("--input", required=True, help="evidence or review JSON")
    evidence_validate.add_argument("--kind", choices=["evidence", "review"], default="evidence")
    evidence_validate.add_argument("--acceptance-catalog", help="project-relative canonical acceptance catalog")
    _add_json(evidence_validate)

    progress = commands.add_parser("progress", help="calculate implementation, verified and accepted effort")
    progress.add_argument("--input", required=True, help="evaluation bundle JSON")
    _add_json(progress)

    record = commands.add_parser("record", help="preview or explicitly append an immutable canonical record")
    record_commands = record.add_subparsers(dest="record_command", required=True)
    record_save = record_commands.add_parser("save")
    record_save.add_argument("--kind", required=True, choices=["specifications", "acceptance", "sprints", "scope_revisions", "transitions", "evidence", "reviews", "tests", "resources", "global_scopes"])
    record_save.add_argument("--input", required=True, help="one canonical JSON record")
    record_save.add_argument("--apply", action="store_true", help="append after validation; default only previews the destination")
    _add_json(record_save)

    readiness = commands.add_parser("readiness", help="evaluate G0-G3; G4/G5 remain unimplemented")
    readiness_commands = readiness.add_subparsers(dest="readiness_command", required=True)
    readiness_evaluate = readiness_commands.add_parser("evaluate", help="evaluate a read-only readiness report")
    readiness_evaluate.add_argument("--gate", required=True, choices=["G0", "G1", "G2", "G3", "G4", "G5"])
    readiness_evaluate.add_argument("--profile", help="readiness profile JSON file (G0-G2)")
    readiness_evaluate.add_argument("--input", help="evaluation bundle JSON for G3")
    readiness_evaluate.add_argument("--stage", choices=["pre_close", "final_close"], default="pre_close")
    readiness_evaluate.add_argument("--discovery", help="Discovery brief JSON file")
    readiness_evaluate.add_argument("--manifest", help="Project Manifest JSON file")
    readiness_evaluate.add_argument("--evidence", help="JSON array of digest-bound evidence references")
    readiness_evaluate.add_argument("--acceptance-catalog", help="project-relative JSON acceptance catalog with exact criterion IDs and evidence references")
    readiness_evaluate.add_argument("--as-of", help="RFC 3339 timestamp for approval expiry checks")
    readiness_evaluate.add_argument("--trust-policy", help="externally protected approval trust policy")
    readiness_evaluate.add_argument("--approval-request", help="JSON request context for signed approval delegation")
    readiness_evaluate.add_argument("--permission-request", help="JSON request for read-only permission inspection")
    _add_json(readiness_evaluate)

    approval = commands.add_parser("approval", help="prepare or verify reusable signed scope approvals")
    approval_commands = approval.add_subparsers(dest="approval_command", required=True)
    approval_digest = approval_commands.add_parser("digest", help="calculate the stable material-scope digest without writing files")
    approval_digest.add_argument("--input", required=True, help="approval v2 JSON payload")
    _add_json(approval_digest)
    approval_verify = approval_commands.add_parser("verify", help="verify a detached OpenSSH signature, protected trust policy and exact request")
    approval_verify.add_argument("--input", required=True, help="repository-relative approval v2 JSON payload")
    approval_verify.add_argument("--request", required=True, help="JSON request context for exact scope/delegation checks")
    approval_verify.add_argument("--trust-policy", help="externally protected trust policy; absent trust remains NEEDS_REVIEW")
    approval_verify.add_argument("--as-of", help="RFC 3339 timestamp for deterministic validity checks")
    _add_json(approval_verify)

    permission = commands.add_parser("permission", help="inspect effective local or GitHub permissions without performing an operation")
    permission_commands = permission.add_subparsers(dest="permission_command", required=True)
    permission_inspect = permission_commands.add_parser("inspect", help="read-only point-in-time permission observation")
    permission_inspect.add_argument("--input", required=True, help="permission-request v1 JSON")
    _add_json(permission_inspect)

    advise = commands.add_parser("advise", help="compare explicit technology candidates using the local versioned catalog")
    advise_commands = advise.add_subparsers(dest="advise_command", required=True)
    for domain in ("stack", "deployment", "starter", "architecture"):
        sub = advise_commands.add_parser(domain, help=f"evaluate {domain} candidates")
        sub.add_argument("--input", required=True, help="versioned evaluation JSON file")
        _add_json(sub)

    cicd = commands.add_parser("cicd", help="estimate local CI/CD consumption or audit a proposed plan")
    cicd_commands = cicd.add_subparsers(dest="cicd_command", required=True)
    for operation in ("estimate", "audit"):
        sub = cicd_commands.add_parser(operation)
        sub.add_argument("--input", required=True, help="CI/CD plan JSON file")
        _add_json(sub)

    ai = commands.add_parser("ai", help="plan bounded provider-neutral AI work")
    ai_commands = ai.add_subparsers(dest="ai_command", required=True)
    ai_plan = ai_commands.add_parser("plan")
    ai_plan.add_argument("--input", required=True, help="AI resource plan JSON file")
    _add_json(ai_plan)

    agent = commands.add_parser("agent", help="describe an agent surface or run a low-impact local diagnostic")
    agent_commands = agent.add_subparsers(dest="agent_command", required=True)
    for operation in ("describe", "doctor"):
        sub = agent_commands.add_parser(operation)
        sub.add_argument("--agent", required=True, choices=["codex", "claude-code", "chatgpt"])
        _add_json(sub)

    adapter = commands.add_parser("adapter", help="plan or audit read-only agent skill projections")
    adapter_commands = adapter.add_subparsers(dest="adapter_command", required=True)
    for operation in ("plan", "audit"):
        sub = adapter_commands.add_parser(operation)
        sub.add_argument("--input", required=True, help="JSON object containing the agent id")
        _add_json(sub)

    skills = commands.add_parser("skills", help="inspect and validate the canonical skills registry")
    skills_commands = skills.add_subparsers(dest="skills_command", required=True)
    skills_list = skills_commands.add_parser("list")
    _add_json(skills_list)
    skills_validate = skills_commands.add_parser("validate")
    _add_json(skills_validate)
    skills_recommend = skills_commands.add_parser("recommend")
    skills_recommend.add_argument("--input", required=True, help="project needs JSON")
    _add_json(skills_recommend)

    mcp = commands.add_parser("mcp", help="inspect inactive MCP candidates and local evaluation plans")
    mcp_commands = mcp.add_subparsers(dest="mcp_command", required=True)
    mcp_list = mcp_commands.add_parser("list")
    _add_json(mcp_list)
    for operation in ("evaluate", "plan"):
        sub = mcp_commands.add_parser(operation)
        sub.add_argument("--input", required=True, help="project needs and effect scope JSON")
        _add_json(sub)

    initialize = commands.add_parser("init", help="prepare a project profile and read-only Bootstrap Plan")
    initialize.add_argument("--profile", help="canonical project profile JSON; without this flag, run the bounded local wizard")
    _add_json(initialize)

    bootstrap = commands.add_parser("bootstrap", help="validate catalogs and plan or explicitly apply a local project scaffold")
    bootstrap_commands = bootstrap.add_subparsers(dest="bootstrap_command", required=True)
    catalog = bootstrap_commands.add_parser("catalog", help="list or validate packaged Bootstrap catalogs")
    catalog.add_argument("operation", choices=["list", "validate"])
    _add_json(catalog)
    for operation in ("plan", "validate"):
        sub = bootstrap_commands.add_parser(operation, help="create a read-only plan or validate a saved plan")
        sub.add_argument("--input", required=True, help="profile JSON for plan; plan JSON for validate")
        _add_json(sub)
    apply = bootstrap_commands.add_parser("apply", help="materialize a valid plan with a separately scoped approval")
    apply.add_argument("--input", required=True, help="saved Bootstrap Plan JSON")
    apply.add_argument("--approval", required=True, help="project-relative approval evidence path")
    _add_json(apply)
    return parser


def _read_json_value(value: str) -> Any:
    try:
        data = json.loads(sys.stdin.read()) if value == "-" else read_json(Path(value))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError, ContextError) as exc:
        raise ContextError("input is not readable valid JSON") from exc
    return data


def _read_json_input(value: str) -> dict[str, Any]:
    data = _read_json_value(value)
    if not isinstance(data, dict):
        raise ContextError("input JSON must contain one object")
    return data


def _emit(value: Any, json_mode: bool) -> None:
    if json_mode:
        print(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2))
        return
    if isinstance(value, dict) and "status" in value:
        print(value["status"])
        for issue in value.get("issues", []):
            print(f"- {issue['severity']}: {issue['message']}")
        for check in value.get("checks", []):
            print(f"- {check['id']}: {check['status']} — {check['reason']}")
        for field in value.get("missing", []):
            print(f"- Missing: {field}")
        for question in value.get("questions", []):
            print(f"- {'Blocking' if question['blocking'] else 'Optional'} question: {question['question']}")
        if value.get("error"):
            print(f"- {value['error']}")
        if value.get("checkpoint"):
            point = value["checkpoint"]
            print(f"Checkpoint {point['id']} (context {point['context_commit']}; containing commit {point['containing_commit'] or 'not yet derived'})")
        if value.get("recovered_context"):
            context = value["recovered_context"]
            print(f"Next action: {context['next_action']}")
            print("No Git or filesystem rollback was performed.")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            print(f"{key}: {item}")
    else:
        print(value)


def _status_exit(report: dict[str, Any]) -> int:
    return {"READY": EXIT_OK, "NEEDS_REVIEW": EXIT_NEEDS_REVIEW, "STALE": EXIT_STALE, "BLOCKED": EXIT_BLOCKED}.get(report.get("status"), EXIT_OPERATION_FAILED)


class _WizardCancelled(Exception):
    pass


def _wizard_input(prompt: str) -> str:
    value = input(prompt).strip()
    if value.casefold() in {"cancel", "quit", "q"}:
        raise _WizardCancelled
    return value


def _csv_answers(prompt: str) -> list[str]:
    value = _wizard_input(prompt)
    return [item.strip() for item in value.split(",") if item.strip()]


def _nested_value(value: dict[str, Any], dotted_path: str) -> Any:
    current: Any = value
    for part in dotted_path.split("."):
        if not isinstance(current, dict):
            return None
        current = current.get(part)
    return current


def _reusable_discovery(root: Path) -> dict[str, Any]:
    for relative in ("docs/specifications/discovery.json", ".specforge/discovery.json"):
        try:
            path = safe_repo_path(root, relative, must_exist=True)
            value = _read_json_input(str(path))
        except (ContextError, OSError):
            continue
        if isinstance(value, dict) and value.get("schema_version") == "1.0.0":
            return value
    return {"schema_version": "1.0.0", "project": {}}


def _interactive_bootstrap(root: Path) -> dict[str, Any]:
    try:
        return _interactive_bootstrap_flow(root)
    except _WizardCancelled:
        return {"status": "CANCELLED", "write_performed": False, "effects": []}


def _interactive_bootstrap_flow(root: Path) -> dict[str, Any]:
    """Bounded wizard: save a local profile only after explicit final confirmation."""
    print("SpecForge init reutiliza Discovery disponible y prepara un plan de solo lectura; no genera el destino.")
    discovery = _reusable_discovery(root)
    project = discovery.setdefault("project", {})
    def text_field(path: str, prompt: str, *, enum: set[str] | None = None) -> str:
        value = _nested_value(discovery, path)
        if isinstance(value, str) and value.strip() and (enum is None or value in enum):
            print(f"Reusing Discovery value for {path}.")
            return value.strip()
        answer = _wizard_input(prompt)
        return answer
    def list_field(path: str, prompt: str, *, allow_empty: bool = False) -> list[str]:
        value = _nested_value(discovery, path)
        if isinstance(value, list) and all(isinstance(item, str) and item.strip() for item in value) and (value or allow_empty):
            print(f"Reusing Discovery values for {path}.")
            return [item.strip() for item in value]
        return _csv_answers(prompt)
    project_id = text_field("project.id", "Project id (lowercase slug): ")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", project_id):
        return {"status": "NEEDS_INPUT", "missing": ["project.id must be a lowercase slug"], "write_performed": False}
    project["id"] = project_id
    name = text_field("project.name", "Project name: ")
    objective = text_field("project.objective", "Objective: ")
    problem = text_field("project.problem", "Problem: ")
    project_types = {"web", "saas", "internal", "automation", "cli"}
    project_type = text_field("project.type", "Type [web/saas/internal/automation/cli]: ", enum=project_types)
    maturity = text_field("project.maturity", "Maturity [prototype/mvp/beta/production/maintenance]: ", enum={"prototype", "mvp", "beta", "production", "maintenance"})
    risk = text_field("project.risk_classification", "Risk [low/moderate/high/critical]: ", enum={"low", "moderate", "high", "critical"})
    visibility = text_field("project.visibility", "Visibility [private/public]: ", enum={"private", "public"})
    target_users = list_field("project.target_users", "Target users (comma-separated): ")
    functional = list_field("requirements.functional", "Functional requirements (comma-separated): ")
    scope = list_field("scope.mvp", "MVP scope (comma-separated): ")
    exclusions = list_field("scope.exclusions", "Exclusions (comma-separated; empty is allowed): ", allow_empty=True)
    constraints = list_field("constraints", "Constraints (comma-separated; empty is allowed): ", allow_empty=True)
    success = list_field("success_criteria", "Success criteria (comma-separated): ")
    catalogs, _catalog_digests = load_bootstrap_catalogs()
    generation_records = {item["profile_id"]: item for item in catalogs["generation_profiles"]["profiles"]}
    compatible_generations = {key: value for key, value in generation_records.items() if project_type in value["project_types"] and key != "external-starter-passthrough"}
    stack_to_generation = {value["advisor_stack_ref"]: key for key, value in compatible_generations.items()}
    recommended_stack = "stack-python-local-automation" if project_type in {"automation", "cli"} else "stack-typescript-node-web"
    print("Stack candidates with owned generation support: " + ", ".join(f"{stack} -> {stack_to_generation[stack]}" for stack in sorted(stack_to_generation)))
    stack_answer = _wizard_input("Preferred stack candidate ID or 'recommended': ")
    stack_id = recommended_stack if stack_answer == "recommended" else stack_answer
    generation_id = stack_to_generation.get(stack_id)
    if not generation_id:
        return {"status": "NEEDS_REVIEW", "missing": ["no owned generation adapter is verified for the requested stack"], "write_performed": False}
    generation = generation_records[generation_id]
    stack_id = generation["advisor_stack_ref"]
    starter_ref = generation["starter_candidate_ref"]
    starter_answer = _wizard_input(f"Starter candidate ID, 'recommended' or 'build-own' [{starter_ref}]: ")
    starter_state = "selected"
    starter_id = starter_ref if starter_answer == "recommended" else starter_answer
    if starter_answer == "build-own":
        starter_state = "build_own"
        starter_id = starter_ref
    if starter_id not in {item["id"] for item in catalogs["starters"]["candidates"]}:
        return {"status": "NEEDS_REVIEW", "missing": ["starter ID is not present in the canonical Starter Registry"], "write_performed": False}

    source_starter = None
    selected_starter = next(item for item in catalogs["starters"]["candidates"] if item["id"] == starter_id)
    if selected_starter["import_strategy"] == "local_source_review_required":
        if stack_id != generation_records.get("external-starter-passthrough", {}).get("advisor_stack_ref"):
            return {"status": "NEEDS_REVIEW", "missing": ["the selected external source has no matching supported passthrough composition"], "write_performed": False}
        generation_id = "external-starter-passthrough"
        generation = generation_records[generation_id]
        if generation_id != "external-starter-passthrough":
            return {"status": "NEEDS_REVIEW", "missing": ["the selected external starter requires the explicit source-passthrough generation profile"], "write_performed": False}
        from specforge.git.inspector import GitInspector as SourceGitInspector
        source_path = _wizard_input("Absolute path to an already available local Git checkout (no download): ")
        try:
            source_snapshot = SourceGitInspector(Path(source_path)).inspect()
        except (GitInspectionError, OSError, ContextError):
            return {"status": "NEEDS_REVIEW", "missing": ["local starter source is not a readable Git repository"], "write_performed": False}
        source_data = {"candidate_id": starter_id, "path": source_path, "expected_commit": source_snapshot.commit, "inventory_sha256": None}
        inventory, _source_files, inventory_digest, source_errors, _security_findings = _inventory_external_starter(
            root, source_data, selected_starter["source"]["repository_identity"], project_id=discovery["project"]["id"]
        )
        if source_errors:
            return {"status": "NEEDS_REVIEW", "missing": source_errors, "write_performed": False}
        license_reference = _wizard_input("Project-relative license review evidence path (must already exist): ")
        try:
            license_file = safe_repo_path(root, license_reference, must_exist=True)
        except ContextError:
            return {"status": "NEEDS_REVIEW", "missing": ["license review evidence must resolve inside the authorized repository"], "write_performed": False}
        if not inventory:
            return {"status": "NEEDS_REVIEW", "missing": ["pinned starter source inventory is empty"], "write_performed": False}
        source_approval = _wizard_input("Project-relative scoped starter import approval evidence path (must already exist): ")
        source_starter = {
            "candidate_id": starter_id, "path": source_path, "expected_commit": source_snapshot.commit,
            "inventory_sha256": inventory_digest, "license_evidence": license_reference,
            "license_evidence_sha256": hashlib.sha256(license_file.read_bytes()).hexdigest(),
            "approval_reference": source_approval,
        }

    ui_options = [*sorted(item["id"] for item in catalogs["uiux"]["profiles"]), *sorted(item["id"] for item in catalogs["uiux"]["resources"])]
    if project_type in {"automation", "cli"}:
        ui_state, ui_id = "not_applicable", None
    else:
        print("UI/UX choices: none, " + ", ".join(ui_options))
        ui_answer = _wizard_input("UI library or declarative visual profile (or 'none'): ")
        ui_state, ui_id = ("not_applicable", None) if ui_answer == "none" else ("selected", ui_answer)

    feature_by_id = {item["id"]: item for item in catalogs["features"]["providers"]}
    feature_input = _wizard_input("Feature selections as provider-id:STATE, comma separated; blank for none: ")
    features = []
    states = {"INCLUDED", "REUSE", "INSTALL_PLANNED", "BUILD_PLANNED", "DEFERRED", "NOT_APPLICABLE"}
    for entry in filter(None, (item.strip() for item in feature_input.split(","))):
        identifier, separator, state = entry.partition(":")
        if not separator or state not in states or identifier not in feature_by_id:
            return {"status": "NEEDS_REVIEW", "missing": [f"invalid feature selection {entry!r}; use a canonical provider ID and explicit state"], "write_performed": False}
        features.append({"state": state, "candidate_id": identifier, "category": feature_by_id[identifier]["category"]})
    deployment_candidates = {item["id"] for item in catalogs["advisors"].get("candidates", []) if item.get("kind") == "deployment"}
    deployment_answer = _wizard_input("Deployment candidate ID or 'undecided': ")
    if deployment_answer != "undecided" and deployment_answer not in deployment_candidates:
        return {"status": "NEEDS_REVIEW", "missing": ["deployment ID is not in the canonical Deployment Advisor catalog"], "write_performed": False}
    deployment = {"state": "undecided", "candidate_id": None} if deployment_answer == "undecided" else {"state": "proposed", "candidate_id": deployment_answer}
    agents_answer = _wizard_input("Agent profiles (codex, claude-code, chatgpt), comma separated; blank for none: ")
    agents = [item.strip() for item in agents_answer.split(",") if item.strip()]
    if len(agents) != len(set(agents)) or any(item not in {"codex", "claude-code", "chatgpt"} for item in agents):
        return {"status": "NEEDS_REVIEW", "missing": ["agent selection contains an unknown or duplicate profile"], "write_performed": False}
    skill_ids = sorted(item["id"] for item in catalogs["skills"].get("skills", []))
    selected_skills_answer = _wizard_input("Owned skill IDs, comma separated; blank for none: ")
    selected_skills = [item.strip() for item in selected_skills_answer.split(",") if item.strip()]
    skill_records = {item["id"]: item for item in catalogs["skills"].get("skills", [])}
    if len(selected_skills) != len(set(selected_skills)) or any(item not in skill_ids for item in selected_skills):
        return {"status": "NEEDS_REVIEW", "missing": ["one or more selected skills are not in the canonical Skills Registry"], "write_performed": False}
    required_surfaces = {"codex": "codex-cli", "claude-code": "claude-code-project-skills", "chatgpt": "agent-skills-format"}
    for skill_id in selected_skills:
        compatibility = set(skill_records[skill_id].get("compatibility", []))
        for agent in agents:
            if required_surfaces[agent] not in compatibility:
                return {"status": "NEEDS_REVIEW", "missing": [f"selected skill {skill_id} has no declared compatibility with {agent}"], "write_performed": False}
    budget_answer = _wizard_input("Additional USD budget: enter 0, an amount requiring separate approval, or 'unknown': ")
    try:
        budget_amount = None if budget_answer.casefold() == "unknown" else float(budget_answer)
    except ValueError:
        return {"status": "NEEDS_INPUT", "missing": ["budget must be a number or 'unknown'"], "write_performed": False}
    if budget_amount is not None and (not math.isfinite(budget_amount) or budget_amount < 0):
        return {"status": "NEEDS_INPUT", "missing": ["budget must be finite and non-negative"], "write_performed": False}
    if budget_amount is None:
        print("A null budget remains UNKNOWN and cannot authorize costed effects.")
    elif budget_amount > 0:
        print("A positive amount is only a requested budget; project-scoped approval is still required.")
    destination = _wizard_input("Absolute destination path: ")
    git_name = _wizard_input("Git author name (explicit; no global identity will be read): ")
    git_email = _wizard_input("Git author email (explicit): ")
    profile_id = f"init-{project_id}"
    if len(profile_id) > 64:
        profile_id = "init-" + project_id[:59].rstrip("-")
    if starter_id != starter_ref and generation_id != "external-starter-passthrough":
        return {"status": "NEEDS_REVIEW", "missing": ["the chosen starter does not have a compatible generation adapter"], "write_performed": False}
    target_path = Path(destination)
    existing_project = False
    try:
        existing_project = target_path.exists() and any(target_path.iterdir())
    except OSError:
        existing_project = True
    profile = {
        "schema_version": "1.0.0", "profile_id": profile_id, "evaluated_on": date.today().isoformat(),
        "destination": destination,
        "discovery": {
            **discovery,
            "project": {**project, "id": project_id, "name": name, "objective": objective, "problem": problem, "target_users": target_users, "type": project_type, "maturity": maturity, "risk_classification": risk, "visibility": visibility},
            "requirements": {**discovery.get("requirements", {}), "functional": functional, "non_functional": discovery.get("requirements", {}).get("non_functional", [])},
            "scope": {**discovery.get("scope", {}), "mvp": scope, "exclusions": exclusions},
            "constraints": constraints, "budget": {"additional_usd": budget_amount},
            "assumptions": discovery.get("assumptions", []), "open_questions": discovery.get("open_questions", []), "success_criteria": success,
        },
        "selections": {"stack": {"state": "proposed", "candidate_id": stack_id}, "starter": {"state": starter_state, "candidate_id": starter_id}, "ui": {"state": ui_state, "candidate_id": ui_id}, "features": features, "deployment": deployment},
        "readiness_profile": None, "source_profile_path": None, "existing_project": existing_project,
        "budget": {"additional_usd": budget_amount, "state": "unknown" if budget_amount is None else "known"}, "simulation": False,
        "generation_profile_id": generation_id, "agents": agents, "selected_skills": selected_skills, "initial_git_baseline": not existing_project,
        "git_author": {"name": git_name, "email": git_email}, "source_starter": source_starter,
    }
    if _wizard_input("Save this profile locally and compute a read-only plan? [y/N]: ").casefold() != "y":
        return {"status": "CANCELLED", "write_performed": False}
    profile_dir = ensure_directory(root, ".specforge/bootstrap/profiles")
    relative = f".specforge/bootstrap/profiles/{project_id}.json"
    try:
        write_immutable(profile_dir / f"{project_id}.json", canonical_json(profile))
    except (OSError, ContextError) as exc:
        return {"status": "BLOCKED", "errors": ["profile could not be saved without overwriting an existing file", exc.__class__.__name__], "write_performed": False}
    return create_bootstrap_plan(root, profile, relative)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    json_mode = bool(getattr(args, "json", False))
    try:
        root = GitInspector().root
        if args.command == "context" and args.context_command == "status":
            report = audit_context(root)
            _emit(report, json_mode)
            return _status_exit(report)
        if args.command == "checkpoint":
            seed = _read_json_input(args.input)
            snapshot = GitInspector(root).inspect()
            record = prepare_checkpoint(seed, snapshot)
            pointer = ContextStore(root).save_checkpoint(record)
            report = {
                "status": "SAVED_LOCAL",
                "checkpoint_id": record["checkpoint_id"],
                "checkpoint_sha256": pointer["checkpoint_sha256"],
                "context_commit": record["git"]["context_commit"],
                "containing_commit": None,
                "historical_path": f".specforge/context/checkpoints/{record['checkpoint_id']}.json",
                "current_pointer": ".specforge/context/current.json",
                "generated_markdown": "docs/operations/checkpoint.md",
                "commit_push_performed": False,
            }
            _emit(report, json_mode)
            return EXIT_OK
        if args.command == "restore":
            report = restore_context(root, args.id)
            _emit(report, json_mode)
            return _status_exit(report)
        if args.command == "context-audit":
            report = audit_context(root, args.id)
            _emit(report, json_mode)
            return _status_exit(report)
        if args.command == "init":
            if not args.profile:
                report = _interactive_bootstrap(root)
            else:
                profile_path = Path(args.profile).resolve(strict=True)
                try:
                    source_rel = profile_path.relative_to(root.resolve(strict=True)).as_posix()
                except ValueError:
                    report = {"status": "BLOCKED", "errors": ["Bootstrap profile must be stored inside the authorized SpecForge repository for reproducible revalidation"], "write_performed": False}
                else:
                    report = create_bootstrap_plan(root, _read_json_input(args.profile), source_rel)
            _emit(report, json_mode)
            return EXIT_OK if report.get("status") in {"PLANNED", "CANCELLED"} else EXIT_NEEDS_REVIEW if report.get("status") == "NEEDS_REVIEW" else EXIT_BLOCKED
        if args.command == "bootstrap":
            if args.bootstrap_command == "catalog":
                report = list_bootstrap_catalogs() if args.operation == "list" else validate_bootstrap_catalogs()
                _emit(report, json_mode)
                return EXIT_OK if report.get("status") == "VALID" else EXIT_OPERATION_FAILED
            if args.bootstrap_command == "plan":
                profile_path = Path(args.input).resolve(strict=True)
                try:
                    source_rel = profile_path.relative_to(root.resolve(strict=True)).as_posix()
                except ValueError:
                    report = {"status": "BLOCKED", "errors": ["Bootstrap profile must be stored inside the authorized SpecForge repository for reproducible revalidation"], "write_performed": False}
                else:
                    report = create_bootstrap_plan(root, _read_json_input(args.input), source_rel)
                _emit(report, json_mode)
                return EXIT_OK if report.get("status") == "PLANNED" else EXIT_NEEDS_REVIEW if report.get("status") == "NEEDS_REVIEW" else EXIT_BLOCKED
            if args.bootstrap_command == "validate":
                report = validate_bootstrap_plan(root, _read_json_input(args.input))
                _emit(report, json_mode)
                return EXIT_OK if report.get("status") == "VALID" else EXIT_STALE if report.get("status") == "STALE" else EXIT_BLOCKED
            report = apply_bootstrap_plan(root, _read_json_input(args.input), args.approval)
            _emit(report, json_mode)
            return EXIT_OK if report.get("status") == "APPLIED_LOCAL" else EXIT_STALE if report.get("status") == "STALE" else EXIT_NEEDS_REVIEW if report.get("status") == "NEEDS_REVIEW" else EXIT_BLOCKED
        if args.command == "discover":
            brief = _read_json_input(args.input)
            required = None
            if args.profile:
                profile = _read_json_input(args.profile)
                profile_errors = validate(packaged_schema("readiness-profile.schema.json"), profile)
                if profile_errors:
                    report = {"status": "INVALID", "errors": profile_errors, "missing": [], "questions": [], "contradictions": []}
                else:
                    controls = _effective_controls(profile)
                    report = analyze_discovery(
                        brief,
                        controls["required_discovery_fields"],
                        non_waivable_fields=controls["non_waivable_discovery_fields"],
                    )
            else:
                report = analyze_discovery(brief, required)
            _emit(report, json_mode)
            return 0 if report["status"] == "COMPLETE" else (EXIT_NEEDS_REVIEW if report["status"] in {"NEEDS_INPUT", "NEEDS_REVIEW"} else EXIT_OPERATION_FAILED)
        if args.command == "manifest" and args.manifest_command == "validate":
            manifest = _read_json_input(args.input)
            report = validate_manifest(root, manifest, as_of=args.as_of)
            _emit(report, json_mode)
            return 0 if report["status"] == "VALID" else EXIT_OPERATION_FAILED
        if args.command == "readiness" and args.readiness_command == "evaluate":
            if args.gate == "G3":
                bundle = _read_json_input(args.input) if args.input else None
                report = evaluate_readiness(root, args.gate, evaluation_bundle=bundle, stage=args.stage, as_of=args.as_of)
                _emit(report, json_mode)
                return _status_exit(report)
            if not args.profile:
                raise ContextError("--profile is required for G0, G1 and G2")
            profile = _read_json_input(args.profile)
            discovery = _read_json_input(args.discovery) if args.discovery else None
            manifest = _read_json_input(args.manifest) if args.manifest else None
            evidence = _read_json_value(args.evidence) if args.evidence else None
            acceptance_catalog = None
            if args.acceptance_catalog:
                acceptance_path = safe_repo_path(root, args.acceptance_catalog, must_exist=True)
                acceptance_catalog = read_json(acceptance_path)
            if evidence is not None and not isinstance(evidence, list):
                raise ContextError("evidence input must be a JSON array")
            approval_request = _read_json_input(args.approval_request) if args.approval_request else None
            permission_request = _read_json_input(args.permission_request) if args.permission_request else None
            if permission_request is not None:
                errors = validate(packaged_schema("permission-request.schema.json"), permission_request)
                if errors:
                    raise ContextError("permission request does not satisfy its versioned contract")
            report = evaluate_readiness(root, args.gate, profile=profile, discovery=discovery, manifest=manifest, evidence=evidence, acceptance_catalog=acceptance_catalog, acceptance_catalog_path=args.acceptance_catalog, as_of=args.as_of, trust_policy_path=Path(args.trust_policy) if args.trust_policy else None, approval_request=approval_request, permission_request=permission_request)
            _emit(report, json_mode)
            return _status_exit(report)
        if args.command == "approval" and args.approval_command == "digest":
            payload = _read_json_input(args.input)
            if not isinstance(payload, dict) or payload.get("schema_version") != "2.0.0":
                raise ContextError("approval digest requires a v2 approval object")
            draft = dict(payload)
            scope = dict(draft.get("scope", {}))
            scope["subject_digest"] = "0" * 64
            draft["scope"] = scope
            errors = validate(packaged_schema("approval-evidence-v2.schema.json"), draft)
            if errors:
                report = {"status": "INVALID", "errors": errors, "permission_granted": False}
                _emit(report, json_mode)
                return EXIT_OPERATION_FAILED
            digest = subject_digest(draft)
            draft["scope"] = {**draft["scope"], "subject_digest": digest}
            report = {"schema_version": "1.0.0", "status": "PREPARED", "approval_id": draft["approval_id"], "scope_digest": digest, "canonical_payload_sha256": hashlib.sha256(canonical_json(draft)).hexdigest(), "canonicalization": "SpecForge canonical_json: UTF-8, sorted keys, two-space indentation, LF terminator", "canonical_payload": draft, "permission_granted": False}
            if validate(packaged_schema("approval-digest-result.schema.json"), report):
                raise ContextError("approval digest output failed its canonical contract")
            _emit(report, json_mode)
            return EXIT_OK
        if args.command == "approval" and args.approval_command == "verify":
            request = _read_json_input(args.request)
            errors = validate(packaged_schema("approval-verification-request.schema.json"), request)
            if errors:
                report = {"schema_version": "1.2.0", "status": "BLOCKED", "reference": args.input, "approval_id": None, "reason": "approval request does not satisfy its versioned contract", "authenticity": "not_verified", "effective_permission": "not_checked", "permission_granted": False, "policy_id": "specforge-core-proportional-assurance", "policy_version": "1.0.0", "policy_sha256": None, "authorization_basis": "NONE", "declarative_scope_eligible": False, "declarative_assurance": "NOT_APPLICABLE", "missing_scope_labels": [], "readiness": "NOT_EVALUATED", "errors": errors}
                _emit(report, json_mode)
                return EXIT_OPERATION_FAILED
            report = verify_approval_v2(root, args.input, Path(args.trust_policy) if args.trust_policy else None, request, as_of=args.as_of)
            if validate(packaged_schema("approval-verification-result.schema.json"), report):
                report = {"schema_version": "1.2.0", "status": "BLOCKED", "reference": args.input, "approval_id": None, "reason": "verification output failed its canonical contract", "authenticity": "not_verified", "effective_permission": "not_checked", "permission_granted": False, "policy_id": "specforge-core-proportional-assurance", "policy_version": "1.0.0", "policy_sha256": None, "authorization_basis": "NONE", "declarative_scope_eligible": False, "declarative_assurance": "NOT_APPLICABLE", "missing_scope_labels": [], "readiness": "NOT_EVALUATED"}
            _emit(report, json_mode)
            return EXIT_OK if report.get("status") == "VERIFIED_VALID" else _status_exit(report)
        if args.command == "permission" and args.permission_command == "inspect":
            request = _read_json_input(args.input)
            errors = validate(packaged_schema("permission-request.schema.json"), request)
            if errors:
                report = {"status": "BLOCKED", "errors": errors, "permission_granted": False}
                _emit(report, json_mode)
                return EXIT_OPERATION_FAILED
            report = inspect_permission(root, request)
            errors = validate(packaged_schema("permission-observation.schema.json"), report)
            if errors:
                report = {"status": "BLOCKED", "errors": ["permission observation failed its output contract"], "permission_granted": False}
                _emit(report, json_mode)
                return EXIT_OPERATION_FAILED
            _emit(report, json_mode)
            return EXIT_OK if report.get("status") == "OBSERVED" else EXIT_NEEDS_REVIEW if report.get("status") in {"NEEDS_REVIEW", "UNKNOWN"} else EXIT_BLOCKED
        if args.command == "spec" and args.spec_command == "validate":
            payload = _read_json_input(args.input)
            records = payload.get("records", payload)
            report = validate_spec_records(root, records, acceptance_catalog=payload.get("acceptance_catalog"))
            _emit(report, json_mode)
            return _status_exit(report)
        if args.command == "trace" and args.trace_command == "audit":
            report = audit_traceability(root, _read_json_value(args.input))
            _emit(report, json_mode)
            return _status_exit(report)
        if args.command == "sprint":
            payload = _read_json_input(args.input)
            plan = payload.get("sprint_plan", payload)
            events = payload.get("transition_events", [])
            complete_bundle = ({key: value for key, value in payload.items() if key != "event"}
                               if isinstance(payload, dict) and isinstance(payload.get("spec_records"), dict) and isinstance(payload.get("sprint_plan"), dict)
                               else None)
            if args.sprint_command == "validate":
                report = validate_sprint_plan(root, plan)
            elif args.sprint_command == "status":
                validation = validate_sprint_plan(root, plan)
                if validation["status"] == "VALID" and complete_bundle is not None:
                    trace = audit_traceability(root, complete_bundle)
                    history = trace.get("transition_history") or {"status": trace.get("status", "BLOCKED"), "states": {}, "issues": trace.get("issues", [])}
                    overall = trace.get("status") if trace.get("status") in {"BLOCKED", "NEEDS_REVIEW", "INVALID"} else history.get("status", "BLOCKED")
                    report = {"status": overall, "history_status": history.get("status"), "plan": validation, "effective_states": history.get("states", {}), "transition_history": history, "traceability": trace, "evidence_states": {f"{item.get('id')}@r{item.get('revision')}": item.get("status") for item in trace.get("evidence", [])}, "review_states": {f"{item.get('id')}@r{item.get('revision')}": item.get("status") for item in trace.get("review_results", [])}, "issues": [*history.get("issues", []), *trace.get("issues", [])], "authorization_granted": False}
                else:
                    history = derive_states(plan, events, root=root) if validation["status"] == "VALID" else {"status": "BLOCKED", "issues": validation.get("issues", [])}
                    report = {"status": history["status"], "plan": validation, "effective_states": history.get("states", {}), "issues": history.get("issues", []), "authorization_granted": False}
            elif args.sprint_command == "next":
                report = next_available(plan, events, approved_scope=validate_sprint_plan(root, plan)["status"] == "VALID", readiness_status=payload.get("readiness_status"), readiness_inputs=payload.get("readiness_inputs"), readiness_result=payload.get("readiness_result"), blockers=payload.get("blockers", []), root=root, evaluation_bundle=complete_bundle)
            else:
                event = payload.get("event")
                report = preview_transition(root, plan, event, events, apply=bool(getattr(args, "apply", False)), evaluation_bundle=complete_bundle)
            _emit(report, json_mode)
            return _status_exit(report) if report.get("status") in {"READY", "BLOCKED", "NEEDS_REVIEW", "STALE", "INVALID"} else EXIT_OK if report.get("status") in {"VALID", "PREVIEW_VALID", "APPLIED_LOCAL", "AVAILABLE", "NO_AVAILABLE_TASK"} else EXIT_OPERATION_FAILED
        if args.command == "evidence" and args.evidence_command == "validate":
            record = _read_json_value(args.input)
            if args.kind == "evidence":
                catalog = None
                if args.acceptance_catalog:
                    catalog = read_json(safe_repo_path(root, args.acceptance_catalog, must_exist=True))
                report = validate_evidence_record(root, record, acceptance_catalog=catalog)
            else:
                review = record.get("review", record) if isinstance(record, dict) else record
                linked_evidence = record.get("evidence_records", []) if isinstance(record, dict) else []
                report = validate_review_record(root, review, linked_evidence, project=review.get("project", {}) if isinstance(review, dict) else {})
            _emit(report, json_mode)
            return EXIT_OK if report.get("status") in {"VALID", "READY"} else EXIT_NEEDS_REVIEW if report.get("status") in {"NEEDS_REVIEW", "STALE"} else EXIT_BLOCKED
        if args.command == "progress":
            report = calculate_progress(root, _read_json_value(args.input))
            _emit(report, json_mode)
            return EXIT_OK if report.get("status") == "CALCULATED" else EXIT_NEEDS_REVIEW if report.get("status") == "NEEDS_REVIEW" else EXIT_BLOCKED
        if args.command == "record" and args.record_command == "save":
            value = _read_json_input(args.input)
            store = RecordStore(root)
            path = store.path_for(args.kind, value)
            if args.apply:
                written = store.save(args.kind, value)
                report = {"status": "SAVED_LOCAL", "kind": args.kind, "path": written.relative_to(root).as_posix(), "immutable": True, "authorization_granted": False, "external_operations": False}
            else:
                errors = store.validate(args.kind, value)
                report = {"status": "PREVIEW_VALID" if not errors else "INVALID", "kind": args.kind, "path": path.relative_to(root).as_posix(), "errors": errors, "write_performed": False, "authorization_granted": False}
            _emit(report, json_mode)
            return EXIT_OK if report["status"] in {"SAVED_LOCAL", "PREVIEW_VALID"} else EXIT_OPERATION_FAILED
        if args.command == "advise":
            report = evaluate_advice(args.advise_command, _read_json_value(args.input))
            _emit(report, json_mode)
            status = report.get("status")
            return EXIT_OK if status in {"RECOMMENDED", "NOT_APPLICABLE"} else EXIT_NEEDS_REVIEW if status == "NEEDS_REVIEW" else EXIT_BLOCKED if status == "BLOCKED" else EXIT_OPERATION_FAILED
        if args.command == "cicd":
            payload = _read_json_value(args.input)
            report = estimate_cicd(payload, root=root) if args.cicd_command == "estimate" else audit_cicd(payload, root=root)
            _emit(report, json_mode)
            status = report.get("status")
            return EXIT_OK if status == "ESTIMATED" else EXIT_NEEDS_REVIEW if status == "NEEDS_REVIEW" else EXIT_BLOCKED if status == "BLOCKED" else EXIT_OPERATION_FAILED
        if args.command == "ai" and args.ai_command == "plan":
            report = plan_ai(_read_json_value(args.input), root=root)
            _emit(report, json_mode)
            status = report.get("status")
            return EXIT_OK if status == "PLANNED" else EXIT_NEEDS_REVIEW if status == "NEEDS_REVIEW" else EXIT_BLOCKED if status == "BLOCKED" else EXIT_OPERATION_FAILED
        if args.command == "agent":
            report = describe_agent(root, args.agent, doctor=args.agent_command == "doctor")
            _emit(report, json_mode)
            if args.agent_command == "doctor" and report.get("status") in {"READY", "NEEDS_REVIEW", "STALE", "BLOCKED", "INVALID"}:
                return _status_exit(report)
            return EXIT_OK if report.get("status") in {"VERIFIED", "SUPPORTED", "MANUAL", "UNKNOWN"} else EXIT_OPERATION_FAILED
        if args.command == "adapter":
            payload = _read_json_input(args.input)
            errors = validate(packaged_schema("adapter-projection-request.schema.json"), payload)
            if errors:
                report = {"status": "INVALID", "issues": errors, "write_performed": False, "authorization_granted": False}
                _emit(report, json_mode)
                return EXIT_OPERATION_FAILED
            agent_id = payload.get("agent")
            report = adapter_plan(root, agent_id) if args.adapter_command == "plan" else adapter_audit(root, agent_id)
            _emit(report, json_mode)
            return EXIT_OK if report.get("status") in {"PLANNED", "MATCH", "NEEDS_REVIEW", "NOT_APPLICABLE"} else EXIT_NEEDS_REVIEW if report.get("status") == "CONFLICT" else EXIT_OPERATION_FAILED
        if args.command == "skills":
            if args.skills_command == "list":
                report = list_skills(root)
            elif args.skills_command == "validate":
                report = validate_skills(root)
            else:
                report = recommend_skills(root, _read_json_value(args.input))
            _emit(report, json_mode)
            return EXIT_OK if report.get("status") in {"VALID", "RECOMMENDED", "NOT_NEEDED"} else EXIT_NEEDS_REVIEW if report.get("status") == "NEEDS_REVIEW" else EXIT_OPERATION_FAILED
        if args.command == "mcp":
            if args.mcp_command == "list":
                report = list_mcp()
            elif args.mcp_command == "evaluate":
                report = evaluate_mcp(_read_json_value(args.input))
            else:
                report = mcp_plan(_read_json_value(args.input))
            _emit(report, json_mode)
            return EXIT_OK if report.get("status") in {"VALID", "NOT_NEEDED"} else EXIT_NEEDS_REVIEW if report.get("status") == "NEEDS_REVIEW" else EXIT_OPERATION_FAILED
        if args.command == "handoff" and args.handoff_command == "create":
            seed = _read_json_input(args.input)
            handoff_record, path = create_handoff(seed, root)
            report = {
                "status": "SAVED_LOCAL",
                "handoff_id": handoff_record["handoff_id"],
                "source_checkpoint": handoff_record["source_checkpoint"],
                "path": path,
                "permission_grant": False,
            }
            _emit(report, json_mode)
            return EXIT_OK
        if args.command == "handoff" and args.handoff_command == "show":
            store = ContextStore(root)
            try:
                handoff_record = store.read_handoff(args.id)
            except UnverifiedLegacyHandoffError:
                handoff_record, _ = store.read_handoff_artifact(args.id)
                report = {
                    "status": "UNVERIFIED_LEGACY",
                    "handoff": handoff_record,
                    "integrity": "unverified_legacy",
                    "permission_grant": False,
                }
                _emit(report, json_mode)
                return EXIT_NEEDS_REVIEW
            report = {"status": "VALID", "handoff": handoff_record, "permission_grant": False}
            _emit(report, json_mode)
            return EXIT_OK
    except (GitInspectionError, ContextError, OSError, ValueError) as exc:
        # Error details are generated by this program and never echo remote URLs or environment values.
        message = exc.__class__.__name__ if isinstance(exc, OSError) else str(exc)
        report = {"status": "BLOCKED", "error": message}
        _emit(report, json_mode)
        return EXIT_OPERATION_FAILED
    return EXIT_OPERATION_FAILED


if __name__ == "__main__":
    raise SystemExit(main())
