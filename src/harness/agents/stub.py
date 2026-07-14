"""Deterministic stub agent for offline harness development and CI."""

from __future__ import annotations

import json
import re
import time

from harness.agents.types import AgentResult
from harness.cases import Budget


class StubAgent:
    """Returns canned answers so graders and CI never need a live LLM."""

    name = "stub"

    def invoke(self, prompt: str, budget: Budget) -> AgentResult:
        started = time.perf_counter()
        # Respect the harness budget even in the stub path.
        _ = budget
        text = prompt.strip().lower()
        output: str
        structured = None
        model_calls = 1

        if "json" in text and "severity" in text:
            structured = {"severity": "high", "summary": "disk full", "owner_team": "sre"}
            output = json.dumps(structured)
        elif match := re.search(r"(\d+)\s*\*\s*(\d+)", prompt):
            a, b = int(match.group(1)), int(match.group(2))
            output = str(a * b)
        elif "what day" in text or "utc" in text or "current time" in text:
            output = "The current UTC time is available via the time tool."
        elif "capital of france" in text:
            output = "Paris"
        else:
            output = f"Stub response for: {prompt.strip()}"

        return AgentResult(
            output=output,
            structured=structured,
            model_calls=model_calls,
            latency_seconds=time.perf_counter() - started,
            metadata={"agent": self.name},
        )
