"""Committed pass-rate floors for CI regression gates."""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import BaseModel, Field

from harness.report import EvalReport


class Baseline(BaseModel):
    """Minimum acceptable metrics for a dataset + agent pair."""

    dataset: str
    agent: str
    min_pass_rate: float = Field(ge=0.0, le=1.0)
    min_passed: int | None = Field(default=None, ge=0)
    notes: str = ""


class BaselineGateResult(BaseModel):
    ok: bool
    baseline: Baseline
    messages: list[str] = Field(default_factory=list)


def load_baseline(path: Path) -> Baseline:
    data = json.loads(path.read_text(encoding="utf-8"))
    return Baseline.model_validate(data)


def check_baseline(report: EvalReport, baseline: Baseline) -> BaselineGateResult:
    messages: list[str] = []
    ok = True

    if report.agent != baseline.agent:
        ok = False
        messages.append(
            f"agent mismatch: report={report.agent!r} baseline={baseline.agent!r}"
        )
    if report.dataset != baseline.dataset and baseline.dataset not in report.dataset:
        # Allow path suffixes; still warn on total mismatch via soft check
        messages.append(
            f"dataset note: report={report.dataset!r} baseline={baseline.dataset!r}"
        )

    if report.pass_rate + 1e-9 < baseline.min_pass_rate:
        ok = False
        messages.append(
            f"pass_rate {report.pass_rate:.1%} < min_pass_rate "
            f"{baseline.min_pass_rate:.1%}"
        )

    if baseline.min_passed is not None and report.passed < baseline.min_passed:
        ok = False
        messages.append(
            f"passed {report.passed} < min_passed {baseline.min_passed}"
        )

    if ok and not messages:
        messages.append(
            f"baseline ok: pass_rate {report.pass_rate:.1%} >= "
            f"{baseline.min_pass_rate:.1%}"
        )

    return BaselineGateResult(ok=ok, baseline=baseline, messages=messages)
