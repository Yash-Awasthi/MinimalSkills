# agent-arch

Load when choosing the control flow for an LLM system or designing an agent loop.

## the ladder

| level | shape | climb when |
| --- | --- | --- |
| 1 | one call | start here |
| 2 | one call + schema/validation | output feeds code |
| 3 | workflow: chain, route, or parallelize fixed steps | steps are known up front and a single call fails the evals |
| 4 | evaluator-optimizer: generate, critique, revise | a clear quality criterion exists and revision measurably helps |
| 5 | single agent loop with tools | steps depend on what tools return |
| 6 | orchestrator + workers | independent subtasks, breadth, or more work than one context holds (see orchestration.md) |
| 7 | checkpointed long-running agent | runs outlast one context window or one process |

Workflows (code decides the path) are cheaper, more predictable and easier to eval than agents (the model decides the path). Choose an agent when you cannot enumerate the steps; choose a workflow when you can.

## agent loop design

- **The loop is simple**: model call, execute tool calls, append results, repeat until the model answers without a tool call. Resist wrapping it in a rigid planner; frontier models plan well, and hand-written planning steps age badly.
- **Limits, in priority order**: (1) token or dollar ceiling, (2) wall-clock deadline, (3) repeated-action detection (same tool and arguments twice with no new information), (4) a step cap as a backstop. Size the cap to the task. 8 steps suits a lookup; a coding or research agent legitimately needs dozens or hundreds. A cap that is too low silently truncates working runs; a cap with no budget behind it is not a cost control.
- **Errors go back to the model** as text it can act on, with whether a retry is sensible. A swallowed error becomes a confident wrong answer. Keep failed attempts in context; the model avoids repeating what it can see failed.
- **Give the model a scratchpad** (a todo list or notes file tool) for long tasks. It is cheaper and more reliable than re-deriving state from a long transcript.
- **Keep the prefix stable.** Append-only history, deterministic serialization, no timestamps or reordering early in the prompt. A changed prefix invalidates the cache and multiplies input cost. To restrict tools mid-run, mask or deny at call time rather than editing the tool list.
- **Human gates are code, not prose.** A write, send, spend or deploy needs a real approval step in the harness. Asking the model nicely to stop does not stop it.
- **Idempotent side effects.** Every write tool accepts an idempotency key or checks existence first, so a retry or resume cannot duplicate the effect.
- **Checkpoint** per step (state in a store keyed by run id) once a run can exceed a couple of minutes or span processes, so a crash resumes instead of restarting.

```ts
for (let i = 0; i < budget.maxSteps && !budget.exhausted(); i++) {
  const turn = await model.step(messages, tools);
  messages.push(turn.message);
  if (!turn.toolCalls.length) return turn.answer;
  for (const call of turn.toolCalls) {
    const r = await tools.run(call);               // timeout and arg validation inside
    messages.push(toolResult(call.id, r.ok ? r.value : `error: ${r.error}${r.retryable ? " (retryable)" : ""}`));
  }
  if (looping(messages)) return stop("repeated_action");
}
return stop("budget");
```

## failure modes

| failure | cause | guard |
| --- | --- | --- |
| infinite or circular loop | no budget, no repeat detection | ceilings plus repeated-action check |
| silent wrong answer | tool error swallowed or truncated | return the error text |
| tool misuse | many overlapping tools, vague descriptions | consolidate, rewrite descriptions, add examples |
| context rot | every tool result kept verbatim | clear stale results, compact, notes file |
| premature "done" | no completion criterion | explicit success check the harness can run |
| runaway spend | cost not tracked | per-run ceiling, alert before it |
| lost state | state only in the window | checkpoint to a store |
| cascade | agents feeding agents unverified | parent verifies; one agent first, measure |

## frameworks

Prefer the provider's plain SDK plus your own loop until a framework earns its place. Framework APIs churn faster than patterns do: the OpenAI Assistants API was shut down on 2026-08-26, and the Vercel AI SDK dropped `maxSteps` for `stopWhen` conditions. Read the installed version's docs before writing framework code, pin the version, and treat any framework snippet in memory as possibly stale. Role-based crew frameworks pay off only when roles truly differ; otherwise a tool loop is cheaper and easier to eval. Computer-use and browser agents need an action allowlist, a per-action timeout and a step cap, and treat every screenshot and page as untrusted (see ai-sec.md in this folder).

## review questions

1. What happens at step 100? At a tool 500? At malformed model output?
2. What stops a spend runaway, and who is told?
3. How do you replay a failed run from its trace?
4. Which eval case would fail if this extra layer were removed? If none, remove it.

## sources

- OpenAI developer docs, Assistants API migration guide (sunset 2026-08-26, migrate to the Responses API).
- AI SDK documentation, loop control (`stopWhen` conditions replace `maxSteps`).
- Anthropic Engineering, "Building effective agents" (2024): workflows versus agents, the five workflow patterns, start simple.
