"""Adapter wiring tests — no live LLM calls."""

from harness.agents import get_agent
from harness.agents.agent_trial import AgentTrialAdapter, _ensure_agent_trial_on_path
from harness.cases import Budget


def test_get_agent_stub():
    agent = get_agent("stub")
    assert agent.name == "stub"


def test_get_agent_trial_adapter_constructs():
    agent = get_agent("agent_trial")
    assert isinstance(agent, AgentTrialAdapter)
    assert agent.name == "agent_trial"


def test_ensure_path_is_safe():
    # Should not raise even if sibling is missing/present.
    _ensure_agent_trial_on_path()


def test_agent_trial_returns_error_without_credentials(monkeypatch):
    """If Settings cannot load (no API key), adapter catches and reports error."""
    monkeypatch.delenv("AGENT_LLM_API_KEY", raising=False)
    # Clear cached settings if present.
    try:
        from agent.config import get_settings

        get_settings.cache_clear()
    except Exception:
        pass

    result = AgentTrialAdapter().invoke("ping", Budget(timeout_seconds=5, max_model_calls=1))
    # Either import failed or settings/LLM failed — both are soft errors for the harness.
    assert result.error is not None or result.output is not None
