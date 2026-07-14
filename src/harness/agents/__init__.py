"""Agent under test adapters."""

from __future__ import annotations

from typing import Literal, Protocol

from harness.cases import Budget
from harness.agents.types import AgentResult


class AgentAdapter(Protocol):
    name: str

    def invoke(self, prompt: str, budget: Budget) -> AgentResult: ...


def get_agent(kind: Literal["stub", "agent_trial"]) -> AgentAdapter:
    if kind == "stub":
        from harness.agents.stub import StubAgent

        return StubAgent()
    if kind == "agent_trial":
        from harness.agents.agent_trial import AgentTrialAdapter

        return AgentTrialAdapter()
    raise ValueError(f"unknown agent: {kind}")


__all__ = ["AgentAdapter", "AgentResult", "get_agent"]
