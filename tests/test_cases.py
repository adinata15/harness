from pathlib import Path

import pytest

from harness.cases import EvalCase, load_dataset


ROOT = Path(__file__).resolve().parents[1]


def test_load_smoke_dataset():
    cases = load_dataset(ROOT / "datasets" / "smoke")
    assert len(cases) == 3
    ids = {c.id for c in cases}
    assert "calc-17-times-4" in ids
    assert all(isinstance(c, EvalCase) for c in cases)


def test_duplicate_ids_rejected(tmp_path: Path):
    path = tmp_path / "bad.yaml"
    path.write_text(
        """
- id: same
  input: a
  expected: a
- id: same
  input: b
  expected: b
""",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate"):
        load_dataset(path)
