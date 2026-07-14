# AI Harness

Evaluation and ops shell around an AI agent: datasets, bounded runners,
graders, reports, and CI regression gates.

**Agent = Model + Harness.** This repo is the harness. The default agent
under test is the sibling [`agent_trial`](../agent_trial) runtime, with a
built-in **stub agent** so the shell stays fully testable without an LLM.

Principles live in [`docs/PRINCIPLES.md`](docs/PRINCIPLES.md).

## Setup

Requires Python 3.11+ and [uv](https://astral.sh/uv/).

```bash
uv sync
```

## Quick start

```bash
# Offline smoke eval (stub agent — no API key)
uv run harness eval datasets/smoke --agent stub

# Gate against committed baseline
uv run harness eval datasets/smoke --agent stub --baseline baselines/smoke.json

# Unit tests (no LLM)
uv run pytest -v
```

### Live agent (`agent_trial`)

Point the runner at the sibling package and configure LLM env vars the
same way `agent_trial` expects (`AGENT_LLM_API_KEY`, optional
`AGENT_LLM_BASE_URL`, etc.):

```bash
# Editable install of the sibling agent (from this repo)
uv pip install -e ../agent_trial

uv run harness eval datasets/smoke --agent agent_trial
```

## Layout

```text
src/harness/          # case loader, runner, graders, report, CLI
datasets/smoke/       # tiny golden set
baselines/            # committed pass-rate floors
tests/                # harness internals (no live LLM)
docs/PRINCIPLES.md    # ratchet, feedforward/feedback, eval pyramid
```

## Case format

YAML or JSON lists of cases:

```yaml
- id: calc-basic
  input: "What is 17 * 4?"
  expected: "68"
  grader: contains          # exact | contains | schema
  budget:
    timeout_seconds: 30
    max_model_calls: 5
```

## Commands

| Command | Purpose |
| --- | --- |
| `harness eval <dataset>` | Run cases, print report |
| `harness eval ... --baseline PATH` | Fail if pass rate drops below baseline |
| `harness eval ... --json` | Machine-readable report on stdout |
| `harness eval ... --agent stub\|agent_trial` | Choose agent under test |
