"""Substring / token containment grader (case-insensitive)."""

from __future__ import annotations

from harness.graders.types import GradeResult


def contains_grade(expected: object, output: str) -> GradeResult:
    if expected is None:
        return GradeResult(
            passed=False,
            score=0.0,
            reason="contains grader requires `expected`",
            failure_tag="missing_expected",
        )
    needle = str(expected).strip().lower()
    haystack = output.lower()
    ok = needle in haystack
    return GradeResult(
        passed=ok,
        score=1.0 if ok else 0.0,
        reason="contains match" if ok else f"output missing {needle!r}",
        failure_tag=None if ok else "missing_expected_text",
    )
