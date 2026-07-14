"""Shared grader result types (kept separate to avoid import cycles)."""

from pydantic import BaseModel, Field


class GradeResult(BaseModel):
    passed: bool
    score: float = Field(ge=0.0, le=1.0)
    reason: str = ""
    failure_tag: str | None = None
