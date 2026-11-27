"""Deterministic schema and JSON input helpers for Sprint 003 contracts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from specforge.context.common import ContextError, format_checker, schema_formats


def read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ContextError(f"could not read valid JSON from {path.name}") from exc


def packaged_schema(name: str) -> dict[str, Any]:
    from specforge.context.common import load_schema
    return load_schema(name)


def check_schema(schema: dict[str, Any]) -> None:
    checker = format_checker()
    unsupported = schema_formats(schema) - set(checker.checkers)
    if unsupported:
        raise ContextError("schema uses unsupported format(s): " + ", ".join(sorted(unsupported)))
    Draft202012Validator.check_schema(schema)


def validate(schema: dict[str, Any], value: Any) -> list[str]:
    check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=format_checker())
    errors = sorted(validator.iter_errors(value), key=lambda item: (list(map(str, item.absolute_path)), item.message))
    messages = []
    for error in errors:
        if error.validator == "format":
            reason = f"format validation failed ({error.validator_value})"
        elif error.validator == "required":
            reason = "required field is missing"
        elif error.validator == "additionalProperties":
            reason = "unexpected property is present"
        else:
            reason = f"schema constraint failed ({error.validator})"
        messages.append(f"/{'/'.join(map(str, error.absolute_path))}: {reason}")
    return messages


def field_value(value: Any, dotted_path: str) -> Any:
    current = value
    for segment in dotted_path.split("."):
        if not isinstance(current, dict) or segment not in current:
            return None
        current = current[segment]
    return current


def nonempty(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return bool(value)
    return True
