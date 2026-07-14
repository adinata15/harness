from harness.report import CaseResult, EvalReport, format_report


def test_format_report_includes_pass_rate():
    report = EvalReport.from_case_results(
        agent="stub",
        dataset="smoke",
        case_results=[
            CaseResult(case_id="ok", passed=True, score=1.0, reason="exact match"),
            CaseResult(
                case_id="bad",
                passed=False,
                score=0.0,
                reason="mismatch",
                failure_tag="exact_mismatch",
            ),
        ],
    )
    text = format_report(report)
    assert "1/2 passed" in text
    assert "[PASS] ok" in text
    assert "[FAIL] bad" in text
    assert report.pass_rate == 0.5
