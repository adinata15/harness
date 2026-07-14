"""JSON Schema grader for structured agent outputs."""

from __future__ import annotations

import json
from typing import Any

from harness.graders.types import GradeResult


def _type_ok(instance: Any, expected_type: str) -> bool:
    if expected_type == "object":
        return isinstance(instance, dict)
    if expected_type == "array":
        return isinstance(instance, list)
    if expected_type == "string":
        return isinstance(instance, str)
    if expected_type == "boolean":
        return isinstance(instance, bool)
    if expected_type == "null":
        return instance is None
    if expected_type == "integer":
        return isinstance(instance, int) and not isinstance(instance, bool)
    if expected_type == "number":
        return isinstance(instance, (int, float)) and not isinstance(instance, bool)
    return False


def _validate(instance: Any, schema: dict[str, Any]) -> list[str]:
    """Minimal JSON Schema subset: type, required, properties, enum, const, items."""
    errors: list[str] = []
    expected_type = schema.get("type")
    if expected_type is not None:
        if expected_type not in {
            "object",
            "array",
            "string",
            "number",
            "integer",
            "boolean",
            "null",
        }:
            errors.append(f"unsupported schema type: {expected_type}")
        elif not _type_ok(instance, expected_type):
            errors.append(f"expected type {expected_type}, got {type(instance).__name__}")

    if "const" in schema and instance != schema["const"]:
        errors.append(f"expected const {schema['const']!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"value not in enum {schema['enum']!r}")

    if isinstance(instance, dict):
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(f"missing required property: {key}")
        for key, subschema in schema.get("properties", {}).items():
            if key in instance:
                errors.extend(_validate(instance[key], subschema))

    if isinstance(instance, list):
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for i, item in enumerate(instance):
                for err in _validate(item, item_schema):
                    errors.append(f"items[{i}]: {err}")

    return errors


def schema_grade(schema: dict[str, Any] | None, payload: Any) -> GradeResult:
    if not schema:
        return GradeResult(
            passed=False,
            score=0.0,
            reason="schema grader requires case.schema",
            failure_tag="missing_schema",
        )

    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except json.JSONDecodeError as exc:
            return GradeResult(
                passed=False,
                score=0.0,
                reason=f"output is not JSON: {exc}",
                failure_tag="invalid_json",
            )

    errors = _validate(payload, schema)
    ok = not errors
    return GradeResult(
        passed=ok,
        score=1.0 if ok else 0.0,
        reason="schema valid" if ok else "; ".join(errors),
        failure_tag=None if ok else "schema_mismatch",
    )
