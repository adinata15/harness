"""Eval reports — human summary + machine-readable JSON."""

from __future__ import annotations

import json
from collections import Counter
from typing import Any

from pydantic import BaseModel, Field

from harness.graders.types import GradeResult


class CaseResult(BaseModel):
    case_id: str
    passed: bool
    score: float
    output: str = ""
    reason: str = ""
    failure_tag: str | None = None
    latency_seconds: float = 0.0
    model_calls: int = 0
    error: str | None = None
    grader: str = ""


class EvalReport(BaseModel):
    agent: str
    dataset: str
    total: int
    passed: int
    failed: int
    pass_rate: float
    mean_score: float
    mean_latency_seconds: float
    failure_tags: dict[str, int] = Field(default_factory=dict)
    cases: list[CaseResult] = Field(default_factory=list)

    @classmethod
    def from_case_results(
        cls, *, agent: str, dataset: str, case_results: list[CaseResult]
    ) -> EvalReport:
        total = len(case_results)
        passed = sum(1 for c in case_results if c.passed)
        failed = total - passed
        mean_score = (sum(c.score for c in case_results) / total) if total else 0.0
        mean_latency = (
            sum(c.latency_seconds for c in case_results) / total if total else 0.0
        )
        tags = Counter(c.failure_tag for c in case_results if c.failure_tag)
        return cls(
            agent=agent,
            dataset=dataset,
            total=total,
            passed=passed,
            failed=failed,
            pass_rate=(passed / total) if total else 0.0,
            mean_score=mean_score,
            mean_latency_seconds=mean_latency,
            failure_tags=dict(tags),
            cases=case_results,
        )


def case_result_from_grade(
    *,
    case_id: str,
    grader: str,
    grade: GradeResult,
    output: str,
    latency_seconds: float,
    model_calls: int,
    error: str | None,
) -> CaseResult:
    passed = grade.passed and not error
    failure_tag = grade.failure_tag
    reason = grade.reason
    if error:
        passed = False
        failure_tag = failure_tag or "agent_error"
        reason = f"agent error: {error}"
    return CaseResult(
        case_id=case_id,
        passed=passed,
        score=grade.score if not error else 0.0,
        output=output,
        reason=reason,
        failure_tag=failure_tag,
        latency_seconds=latency_seconds,
        model_calls=model_calls,
        error=error,
        grader=grader,
    )


def report_to_dict(report: EvalReport) -> dict[str, Any]:
    return report.model_dump()


def format_report(report: EvalReport) -> str:
    lines = [
        f"Agent:     {report.agent}",
        f"Dataset:   {report.dataset}",
        f"Results:   {report.passed}/{report.total} passed "
        f"({report.pass_rate:.1%})",
        f"Mean score:{report.mean_score: .3f}",
        f"Mean lat.: {report.mean_latency_seconds:.3f}s",
    ]
    if report.failure_tags:
        tags = ", ".join(f"{k}={v}" for k, v in sorted(report.failure_tags.items()))
        lines.append(f"Failures:  {tags}")
    lines.append("")
    for case in report.cases:
        mark = "PASS" if case.passed else "FAIL"
        lines.append(f"  [{mark}] {case.case_id}: {case.reason}")
    return "\n".join(lines)


def dump_report_json(report: EvalReport) -> str:
    return json.dumps(report_to_dict(report), indent=2, ensure_ascii=False)
