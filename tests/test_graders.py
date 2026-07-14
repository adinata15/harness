from harness.cases import EvalCase
from harness.graders import contains_grade, exact_grade, grade_case, schema_grade


def test_exact_grade_normalizes_whitespace_and_case():
    result = exact_grade("Paris", "  paris  ")
    assert result.passed
    assert result.score == 1.0


def test_exact_grade_fails_on_mismatch():
    result = exact_grade("Paris", "London")
    assert not result.passed
    assert result.failure_tag == "exact_mismatch"


def test_contains_grade():
    assert contains_grade("68", "The answer is 68.").passed
    assert not contains_grade("68", "The answer is 67.").passed


def test_schema_grade_accepts_valid_object():
    schema = {
        "type": "object",
        "required": ["severity"],
        "properties": {"severity": {"type": "string", "enum": ["low", "high"]}},
    }
    result = schema_grade(schema, {"severity": "high", "extra": 1})
    assert result.passed


def test_schema_grade_rejects_invalid_json_string():
    result = schema_grade({"type": "object"}, "not-json")
    assert not result.passed
    assert result.failure_tag == "invalid_json"


def test_grade_case_dispatches():
    case = EvalCase(id="c1", input="x", expected="ab", grader="contains")
    assert grade_case(case, "xxabxx").passed
