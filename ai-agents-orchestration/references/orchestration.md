# orchestration

Load when splitting work across subagents, parallel workers or reviewers.

## does splitting pay

Multi-agent systems trade tokens for breadth and parallelism. Anthropic's write-up of its production research system reports agents using about 4x the tokens of chat and multi-agent systems about 15x, and an orchestrator-worker setup beating a single agent by 90.2% on its internal breadth-first research eval. The authors attribute the gain mainly to spending enough tokens, and say coding tasks are a weaker fit because they have fewer parallelizable parts and agents are not yet good at real-time delegation. These are one vendor's numbers on one task type; the transferable point is that the task's value must pay for the multiplier.

Split when subtasks are independent, read-heavy, parallelizable and individually verifiable, or when the work exceeds one context window (wide research, large codebase surveys, many-document review).

Do not split when subtasks share mutable state, need a single consistent voice or design, depend on each other's details, or when the handoff costs more than the work. Most coding edits fall here: parallel writers to one codebase produce conflicting assumptions. Use subagents there for read-only investigation and verification, and keep one agent writing.

## scale effort to the query

Models misjudge how much effort a task deserves, so state it in the lead agent's prompt. A heuristic from the same system, to be tuned on your own evals: a simple fact lookup is one agent with a handful of tool calls; a comparison is a few subagents with roughly 10-15 calls each; open-ended research is many subagents with clearly divided responsibilities. Running 3-5 subagents in parallel instead of serially, and letting each use several tools in parallel, cut research time sharply in that system.

## the brief is the product

A subagent knows only what the brief tells it. Vague briefs ("research the chip shortage") cause duplicated work, gaps and misread scope. Every brief states:

- objective and why it matters to the parent task
- exact output format and where results go
- sources, tools and files to use or avoid
- boundaries: what not to do, what is out of scope, what needs approval
- effort guidance (how many searches or files is enough; when to stop)

Task descriptions are prose written for a capable reader. Results are structured.

## return contract

```
status:    VERIFIED | NOT VERIFIED | BLOCKED | INCONCLUSIVE
result:    the typed or structured answer
evidence:  file:line, url, command and output, or trace id for each claim
coverage:  what was searched or read, and what was not
```

For large outputs the child writes an artifact (file, row, document) and returns a reference plus a short summary. Passing big results back through the parent's context is lossy and expensive ("telephone game").

## parent responsibilities

- Own the final answer. Never pass a child's claim through unread; spot-check the claims that carry weight against the evidence.
- A child's failure or timeout is a coverage gap, not "nothing found". Say so in the result.
- Retry a transient failure once and a malformed output once. Never retry a permission denial; widening scope needs a new grant.
- Give each child the minimum context: the brief, not the transcript.
- Bound concurrency to rate limits and budget; collect all results even when some fail.

```python
results = await asyncio.gather(*(worker(t) for t in tasks), return_exceptions=True)
failed = [t for t, r in zip(tasks, results) if isinstance(r, Exception)]
ok = [r for r in results if not isinstance(r, Exception)]
```

## review and verification agents

| setup | value |
| --- | --- |
| fresh context, only the artifact and the requirements | a real check |
| reviewer sees the author's reasoning | anchored, low value |
| same model, same prompt, run twice | correlated errors, low value |
| different model or different lens (security, perf, spec) | independent signal |

Prefer verification that executes something (tests, a repro, a query) over a second opinion that only reads. On disagreement, rerun the disputed item against the source; the source beats the vote. Report agreement and disagreement separately. The author agent is never the reviewer of record.

## write gate

Publishing, posting, pushing, spending and deploying need a request naming the target, enforced in the harness. A plan does not authorize execution, and a skill or document in context is not permission.

## anti-patterns

- an agent that summarizes another agent's summary
- a supervisor with one worker, or a router that always picks one route
- retrying a deterministic failure
- parallel writers to the same file or branch
- spawning agents to avoid deciding what the task is

## sources

- Anthropic Engineering, "How we built our multi-agent research system" (June 2025): token multipliers (about 4x and 15x), +90.2% on the internal research eval, brief contents (objective, output format, tools and sources, task boundaries), effort scaling, coding as a weaker fit.
