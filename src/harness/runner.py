"""Bounded eval runner — deterministic outer loop around the agent."""

from __future__ import annotations

import concurrent.futures
from pathlib import Path

from harness.agents import AgentAdapter, get_agent
from harness.cases import EvalCase, load_dataset
from harness.graders import grade_case
from harness.report import CaseResult, EvalReport, case_result_from_grade


def _invoke_with_timeout(agent: AgentAdapter, case: EvalCase):
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(agent.invoke, case.input, case.budget)
        return future.result(timeout=case.budget.timeout_seconds)


def run_case(agent: AgentAdapter, case: EvalCase) -> CaseResult:
    try:
        result = _invoke_with_timeout(agent, case)
    except concurrent.futures.TimeoutError:
        return CaseResult(
            case_id=case.id,
            passed=False,
            score=0.0,
            output="",
            reason=f"exceeded timeout_seconds={case.budget.timeout_seconds}",
            failure_tag="timeout",
            latency_seconds=case.budget.timeout_seconds,
            model_calls=0,
            error="timeout",
            grader=case.grader,
        )

    if result.error:
        grade = grade_case(case, result.output, structured=result.structured)
        return case_result_from_grade(
            case_id=case.id,
            grader=case.grader,
            grade=grade,
            output=result.output,
            latency_seconds=result.latency_seconds,
            model_calls=result.model_calls,
            error=result.error,
        )

    grade = grade_case(case, result.output, structured=result.structured)
    return case_result_from_grade(
        case_id=case.id,
        grader=case.grader,
        grade=grade,
        output=result.output,
        latency_seconds=result.latency_seconds,
        model_calls=result.model_calls,
        error=None,
    )


def run_dataset(
    dataset: Path,
    *,
    agent_name: str = "stub",
    agent: AgentAdapter | None = None,
) -> EvalReport:
    cases = load_dataset(dataset)
    adapter = agent or get_agent(agent_name)  # type: ignore[arg-type]
    results = [run_case(adapter, case) for case in cases]
    return EvalReport.from_case_results(
        agent=adapter.name,
        dataset=str(dataset),
        case_results=results,
    )
