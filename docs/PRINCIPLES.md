# AI Harness Principles

## What a harness is

**Agent = Model + Harness.** The model is raw reasoning. The harness is
everything else that makes it reliable: tools, memory, guardrails,
verification, orchestration, and observability.

This repo owns the **outer shell** — cases, runners, graders, reports,
and CI gates. The agent runtime (model ⇄ tools loop) lives elsewhere
(e.g. sibling `agent_trial`).

## Core principles

1. **Engineer the environment, not the vibes.** When the agent fails,
   encode a structural fix (schema, linter, hook, permission, grader).
   Do not only add “please don’t do X” to the prompt.

2. **Ratchet only.** Harness changes should prevent recurrence. Every
   rule in guides should trace to a real failure; delete aspirational
   noise. The harness tightens over time; it should not loosen “just
   this once.”

3. **Feedforward + feedback.** Guides (system prompt, `AGENTS.md`, tool
   docs) steer before action. Sensors (tests, typechecks, exact graders,
   rubrics) verify after. Prefer sensors over more prose.

4. **Deterministic outer loop, stochastic inner loop.** The harness owns
   case selection, timeouts, token/call caps, scoring, and CI gates. The
   model only decides inside those bounds.

5. **Computational checks before LLM judges.** Exact match, JSON schema,
   AST-safe tools, unit tests, and linters first; LLM-as-judge only where
   deterministic scoring cannot reach.

6. **Least privilege tools.** One registry; typed args; no `eval()` on
   model output; human-in-the-loop for consequential actions.

7. **Information parity.** If a human needs a convention to succeed, the
   agent must be able to read it programmatically.

8. **Observability is load-bearing.** Without traces (prompts, tool I/O,
   tokens, cost, failure class), you cannot classify failures or tighten
   the harness.

9. **Keep the harness rippable.** As models improve, remove redundant
   “smart” middleware. Start minimal; add layers only when simple
   controls fail.

10. **Prompts and tools are versioned artifacts.** Git + review + eval
    gate on every change, same as code.

## Eval pyramid

| Layer | What | Cost |
| --- | --- | --- |
| Unit | Tools & middleware as plain functions, no LLM | Free, every commit |
| Integration | Agent loop with a fake/recorded model | Cheap |
| Evals | Real LLM on a golden dataset, scored | Pre-release |
| Online | A/B + user feedback + trace sampling in prod | Ongoing |

Ship layers in that order. Every prompt or model change should run the
eval suite before shipping.

## Failure → harness loop

```
observe failure → classify → encode constraint → re-run evals
```

Each recurring failure becomes a guide line, tool constraint, or sensor —
not a one-off retry.
