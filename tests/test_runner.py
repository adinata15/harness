from pathlib import Path

from harness.agents.stub import StubAgent
from harness.cases import Budget, EvalCase
from harness.runner import run_case, run_dataset


ROOT = Path(__file__).resolve().parents[1]


def test_stub_run_case_math():
    case = EvalCase(
        id="math",
        input="What is 17 * 4?",
        expected="68",
        grader="contains",
        budget=Budget(timeout_seconds=5, max_model_calls=2),
    )
    result = run_case(StubAgent(), case)
    assert result.passed
    assert result.output == "68"


def test_run_smoke_dataset_offline():
    report = run_dataset(ROOT / "datasets" / "smoke", agent_name="stub")
    assert report.total == 3
    assert report.failed == 0
    assert report.pass_rate == 1.0
    assert report.agent == "stub"
