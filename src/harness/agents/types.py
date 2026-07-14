"""Shared agent-run result types."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class AgentResult(BaseModel):
    """What the harness captures from one bounded agent invocation."""

    output: str
    structured: Any | None = None
    model_calls: int = 0
    latency_seconds: float = 0.0
    error: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
