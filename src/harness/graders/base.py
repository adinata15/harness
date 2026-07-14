"""Grader protocol and dispatcher."""

from __future__ import annotations

from typing import Any

from harness.cases import EvalCase
from harness.graders.contains import contains_grade
from harness.graders.exact import exact_grade
from harness.graders.schema import schema_grade
from harness.graders.types import GradeResult

__all__ = ["GradeResult", "grade_case"]


def grade_case(case: EvalCase, output: str, structured: Any | None = None) -> GradeResult:
    """Score one case. Prefer computational graders over vibes."""
    if case.grader == "exact":
        return exact_grade(case.expected, output)
    if case.grader == "contains":
        return contains_grade(case.expected, output)
    if case.grader == "schema":
        payload = structured if structured is not None else output
        return schema_grade(case.json_schema, payload)
    raise ValueError(f"unknown grader: {case.grader}")
