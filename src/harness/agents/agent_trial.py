"""Adapter for the sibling `agent_trial` LangChain agent runtime."""

from __future__ import annotations

import sys
import time
import uuid
from pathlib import Path

from harness.agents.types import AgentResult
from harness.cases import Budget


def _ensure_agent_trial_on_path() -> None:
    """Allow importing `agent` from the sibling package without a prior install."""
    try:
        import agent  # noqa: F401

        return
    except ImportError:
        pass

    sibling_src = Path(__file__).resolve().parents[4] / "agent_trial" / "src"
    # parents: agents -> harness -> src -> harness-repo -> code/
    # Wait: __file__ = .../harness/src/harness/agents/agent_trial.py
    # parents[0]=agents, [1]=harness, [2]=src, [3]=harness repo, [4]=code
    if sibling_src.is_dir() and str(sibling_src) not in sys.path:
        sys.path.insert(0, str(sibling_src))


class AgentTrialAdapter:
    """Invoke `agent_trial` once per case with timeout and call budget."""

    name = "agent_trial"

    def invoke(self, prompt: str, budget: Budget) -> AgentResult:
        started = time.perf_counter()
        try:
            _ensure_agent_trial_on_path()
            from langchain.messages import AIMessage, HumanMessage

            from agent.agent import build_agent
            from agent.config import Settings
        except ImportError as exc:
            return AgentResult(
                output="",
                latency_seconds=time.perf_counter() - started,
                error=(
                    "agent_trial is not importable. Install it "
                    "(`uv pip install -e ../agent_trial`) or keep the sibling "
                    f"checkout at ../agent_trial. Underlying error: {exc}"
                ),
                metadata={"agent": self.name},
            )

        try:
            settings = Settings(max_model_calls=budget.max_model_calls)  # type: ignore[call-arg]
            # Override timeout from harness budget when settings allow.
            settings.llm_timeout_seconds = min(
                settings.llm_timeout_seconds, budget.timeout_seconds
            )
            agent = build_agent(settings)
            config = {
                "configurable": {"thread_id": f"harness-{uuid.uuid4()}"},
                "recursion_limit": max(budget.max_model_calls * 2, 10),
            }

            # Wall-clock bound: langchain/openai client timeout handles HTTP;
            # we also enforce an overall deadline after invoke returns / errors.
            result = agent.invoke(
                {"messages": [HumanMessage(prompt)]},
                config=config,
            )
            messages = result.get("messages", [])
            output = ""
            model_calls = 0
            for message in messages:
                if isinstance(message, AIMessage):
                    if message.tool_calls:
                        model_calls += 1
                    elif message.content:
                        model_calls += 1
                        if isinstance(message.content, str):
                            output = message.content
                        else:
                            output = str(message.content)

            # Prefer last non-empty AI text content
            for message in reversed(messages):
                if isinstance(message, AIMessage) and message.content and not message.tool_calls:
                    output = (
                        message.content
                        if isinstance(message.content, str)
                        else str(message.content)
                    )
                    break

            elapsed = time.perf_counter() - started
            if elapsed > budget.timeout_seconds:
                return AgentResult(
                    output=output,
                    model_calls=model_calls,
                    latency_seconds=elapsed,
                    error=f"exceeded timeout_seconds={budget.timeout_seconds}",
                    metadata={"agent": self.name},
                )

            return AgentResult(
                output=output,
                model_calls=model_calls,
                latency_seconds=elapsed,
                metadata={"agent": self.name},
            )
        except Exception as exc:  # noqa: BLE001 — harness must capture agent failures
            return AgentResult(
                output="",
                latency_seconds=time.perf_counter() - started,
                error=str(exc),
                metadata={"agent": self.name},
            )
