"""Normalized exact-match grader."""

from __future__ import annotations

from harness.graders.types import GradeResult


def _normalize(value: object) -> str:
    text = str(value).strip().lower()
    return " ".join(text.split())


def exact_grade(expected: object, output: str) -> GradeResult:
    if expected is None:
        return GradeResult(
            passed=False,
            score=0.0,
            reason="exact grader requires `expected`",
            failure_tag="missing_expected",
        )
    ok = _normalize(expected) == _normalize(output)
    return GradeResult(
        passed=ok,
        score=1.0 if ok else 0.0,
        reason="exact match" if ok else f"expected {_normalize(expected)!r}, got {_normalize(output)!r}",
        failure_tag=None if ok else "exact_mismatch",
    )
