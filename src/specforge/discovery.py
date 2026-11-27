"""Partial Discovery brief validation and deterministic completeness questions."""

from __future__ import annotations

from typing import Any

from specforge.contracts import field_value, nonempty, packaged_schema, validate


DISCOVERY_SCHEMA = "discovery-brief.schema.json"
DEFAULT_REQUIRED_FIELDS = [
    "project.id", "project.name", "project.objective", "project.problem", "project.target_users", "project.type",
    "project.maturity", "project.risk_classification", "project.visibility",
    "requirements.functional", "requirements.non_functional", "scope.mvp", "scope.exclusions",
    "constraints", "budget.additional_usd", "assumptions", "open_questions", "success_criteria",
]
QUESTION_TEXT = {
    "project.objective": "¿Qué resultado medible se busca?",
    "project.problem": "¿Qué problema concreto se quiere resolver?",
    "project.target_users": "¿Quiénes son los usuarios objetivo?",
    "project.type": "¿Qué tipo de proyecto describe mejor la solución?",
    "project.maturity": "¿Qué nivel de madurez se espera?",
    "project.risk_classification": "¿Qué clasificación de riesgo aplica y por qué?",
    "project.visibility": "¿El proyecto será público o privado?",
    "scope.mvp": "¿Qué incluye el alcance mínimo viable?",
    "scope.exclusions": "¿Qué queda fuera del alcance?",
    "constraints": "¿Qué restricciones deben respetarse?",
    "success_criteria": "¿Cómo se comprobará que el resultado tuvo éxito?",
}


def _decision_marks_not_applicable(brief: dict[str, Any], field: str) -> bool:
    refs = {f"discovery.{field}", field}
    for decision in brief.get("decision_register", []):
        if decision.get("subject_ref") in refs and decision.get("status") == "not_applicable" and decision.get("evidence_reference"):
            return True
    return False


def _field_is_recorded(brief: dict[str, Any], field: str) -> bool:
    value = field_value(brief, field)
    if nonempty(value):
        return True
    if field in {"requirements.non_functional", "scope.exclusions", "constraints", "assumptions", "open_questions"} and isinstance(value, list):
        return True
    return False


def analyze_discovery(brief: Any, required_fields: list[str] | None = None) -> dict[str, Any]:
    errors = validate(packaged_schema(DISCOVERY_SCHEMA), brief)
    if errors:
        return {"status": "INVALID", "errors": errors, "missing": [], "questions": [], "contradictions": []}
    assert isinstance(brief, dict)
    required = required_fields or DEFAULT_REQUIRED_FIELDS
    missing = [field for field in required if not _field_is_recorded(brief, field) and not _decision_marks_not_applicable(brief, field)]
    questions = []
    for field in missing:
        existing = next((item for item in brief.get("open_questions", []) if item["field"] == field), None)
        questions.append({
            "field": field,
            "question": existing["question"] if existing else QUESTION_TEXT.get(field, f"Provide {field} or record why it is not applicable."),
            "blocking": True,
            "source": "recorded_open_question" if existing else "deterministic_missing_field",
        })
    questions.extend({"field": item["field"], "question": item["question"], "blocking": item["blocking"], "source": "recorded_open_question"}
                     for item in brief.get("open_questions", []) if item["field"] not in missing)

    contradictions = [item for item in brief.get("explicit_contradictions", []) if item["status"] == "open"]
    by_subject: dict[str, set[str]] = {}
    for decision in brief.get("decision_register", []):
        by_subject.setdefault(decision["subject_ref"], set()).add(decision["status"])
    for subject, states in sorted(by_subject.items()):
        if len(states) > 1:
            contradictions.append({"id": "decision-conflict", "description": f"Conflicting decision states for {subject}", "status": "open"})
    status = "NEEDS_INPUT" if missing or contradictions or any(item["blocking"] for item in questions) else "COMPLETE"
    return {
        "status": status,
        "errors": [],
        "missing": missing,
        "questions": questions,
        "contradictions": contradictions,
        "decision_states": {item["subject_ref"]: item["status"] for item in brief.get("decision_register", [])},
        "readiness_granted": False,
    }
