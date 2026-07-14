"""Eval case schema and loaders (YAML / JSON)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator


class Budget(BaseModel):
    """Hard bounds the harness enforces around a single agent run."""

    timeout_seconds: float = Field(default=60.0, gt=0)
    max_model_calls: int = Field(default=15, ge=1)


class EvalCase(BaseModel):
    """One golden-set entry the outer loop will run and score."""

    model_config = ConfigDict(populate_by_name=True)

    id: str
    input: str
    expected: Any = None
    grader: Literal["exact", "contains", "schema"] = "contains"
    budget: Budget = Field(default_factory=Budget)
    tags: list[str] = Field(default_factory=list)
    # For grader=schema: JSON Schema object the output must satisfy.
    # YAML/JSON key remains `schema` via alias.
    json_schema: dict[str, Any] | None = Field(default=None, alias="schema")

    @field_validator("id")
    @classmethod
    def _non_empty_id(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("case id must be non-empty")
        return value


def _parse_case_list(raw: Any, source: Path) -> list[EvalCase]:
    if not isinstance(raw, list):
        raise ValueError(f"{source}: expected a list of cases, got {type(raw).__name__}")
    cases = [EvalCase.model_validate(item) for item in raw]
    ids = [c.id for c in cases]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{source}: duplicate case ids")
    return cases


def load_cases_file(path: Path) -> list[EvalCase]:
    """Load cases from a single .yaml / .yml / .json file."""
    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    if suffix in {".yaml", ".yml"}:
        raw = yaml.safe_load(text)
    elif suffix == ".json":
        raw = json.loads(text)
    else:
        raise ValueError(f"unsupported case file type: {path}")
    return _parse_case_list(raw, path)


def load_dataset(path: Path) -> list[EvalCase]:
    """Load all cases from a file or a directory of case files.

    Directory load order is sorted by filename for stable CI runs.
    """
    path = path.resolve()
    if path.is_file():
        return load_cases_file(path)
    if not path.is_dir():
        raise FileNotFoundError(f"dataset not found: {path}")

    files = sorted(
        p
        for p in path.iterdir()
        if p.is_file() and p.suffix.lower() in {".yaml", ".yml", ".json"}
    )
    if not files:
        raise FileNotFoundError(f"no case files in dataset directory: {path}")

    cases: list[EvalCase] = []
    seen: set[str] = set()
    for file in files:
        for case in load_cases_file(file):
            if case.id in seen:
                raise ValueError(f"duplicate case id across dataset: {case.id}")
            seen.add(case.id)
            cases.append(case)
    return cases
