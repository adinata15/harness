from pathlib import Path

from harness.baseline import check_baseline, load_baseline
from harness.report import CaseResult, EvalReport


ROOT = Path(__file__).resolve().parents[1]


def test_load_smoke_baseline():
    baseline = load_baseline(ROOT / "baselines" / "smoke.json")
    assert baseline.agent == "stub"
    assert baseline.min_pass_rate == 1.0


def test_baseline_gate_passes():
    baseline = load_baseline(ROOT / "baselines" / "smoke.json")
    report = EvalReport.from_case_results(
        agent="stub",
        dataset="datasets/smoke",
        case_results=[
            CaseResult(case_id="a", passed=True, score=1.0),
            CaseResult(case_id="b", passed=True, score=1.0),
            CaseResult(case_id="c", passed=True, score=1.0),
        ],
    )
    gate = check_baseline(report, baseline)
    assert gate.ok


def test_baseline_gate_fails_on_regression():
    baseline = load_baseline(ROOT / "baselines" / "smoke.json")
    report = EvalReport.from_case_results(
        agent="stub",
        dataset="datasets/smoke",
        case_results=[
            CaseResult(case_id="a", passed=True, score=1.0),
            CaseResult(case_id="b", passed=False, score=0.0, failure_tag="exact_mismatch"),
            CaseResult(case_id="c", passed=True, score=1.0),
        ],
    )
    gate = check_baseline(report, baseline)
    assert not gate.ok
    assert any("pass_rate" in m for m in gate.messages)
