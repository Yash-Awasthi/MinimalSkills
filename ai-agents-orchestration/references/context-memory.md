# context-memory

Load when designing what the model sees, what it remembers, or whether to retrieve.

## principle

Context is a finite attention budget. As it grows, recall of any one fact and adherence to any one instruction degrade ("context rot"), even well below the window limit. The goal is the smallest set of high-signal tokens that makes the next step correct, not the largest set that fits.

## layout

Order for cache hits and recall:

1. Stable prefix: tools, system rules, durable instructions. Never edit it mid-run.
2. Semi-stable: project context, documents that persist across turns.
3. Dynamic: conversation, tool results, the current request.

For long documents, put the documents first and the question or task after them; restate the task if the evidence is long. Fence evidence and label it as data with ids.

Do not hold fixed percentage budgets as law. Do measure: log tokens per block on a real run, then trim the biggest low-value block first (usually stale tool output).

## strategies

| strategy | use when | cost |
| --- | --- | --- |
| just-in-time retrieval: keep identifiers (paths, ids, queries), let the model fetch with tools (grep, glob, read range, query) | exploratory tasks, code, evolving data | extra tool calls, slower |
| upfront retrieval (RAG): fetch before the model runs | latency-sensitive, well-bounded questions, permissioned corpora | retrieval misses are invisible to the model |
| long context + prompt caching: load the whole corpus once | corpus fits with margin, stable, queried repeatedly (Anthropic's guidance at the time of the contextual-retrieval post: under about 200k tokens, roughly 500 pages, skip retrieval) | large cached prefix, still subject to rot |
| compaction: summarize the history when it nears the limit | long single-thread tasks | lossy; a dropped constraint repeats the mistake |
| clear stale tool results | after a result has been used | none if the conclusion was kept |
| notes file / todo tool the model writes and re-reads | multi-hour tasks, resumable work | small |
| subagents with clean contexts returning short summaries | wide search, heavy reading | tokens (orchestration.md) |

A hybrid is normal: a few always-loaded facts, plus tools to pull the rest on demand.

## RAG, when you do use it

- Retrieval and generation are separate systems: evaluate retrieval alone (is the right chunk in the top k) before touching the prompt. If it is not in the top k, no prompt fixes it.
- Hybrid search: keyword (BM25) plus vectors. Embeddings alone miss ids, error codes and names.
- Give each chunk context of its own (document title, section, a one-line summary prepended before embedding). Anthropic's "contextual retrieval" prepends a short (about 50-100 token) generated context to each chunk before embedding and before building the keyword index. On its own test sets (codebases, fiction, papers) the top-20 retrieval failure rate fell from 5.7% to 2.9% (a 49% reduction) with contextual embeddings plus contextual BM25, and to 1.9% (67%) with a reranker added. That is one narrow metric (is the gold chunk in the top 20) on one vendor's data: measure it on yours before paying to re-embed everything.
- Chunk on structure (headings, function boundaries, table rows), not a fixed token count. 300-800 tokens is a starting point to tune against recall@k, not a rule. A chunk that splits a table or a function is a retrieval miss.
- Retrieve wide, rerank narrow (for example 30 to 5-10). Measure whether the reranker pays for its added call.
- Every chunk carries source id, section and fetch date into the answer, so claims can be checked and retracted.
- Reindex everything when the embedding model changes; vectors from two models are not comparable. Pin the model revision.
- Partition by tenant and permission at query time, not by prompt. Deletion at the source must reach the index.

| symptom | fix |
| --- | --- |
| misses an obvious document | add keyword search, raise k, fix chunk boundaries |
| cites the wrong document | rerank, require a supporting quote |
| mixes tenants | filter by tenant key in the query itself |
| stale answers | store as-of dates, filter or rank by them |
| overflow | summarize conversation, never the evidence |

## compaction

Keep: decisions and their reasons, constraints, open questions, identifiers, the current plan, failing tests or errors still unresolved. Drop: dead-end reasoning, repeated tool output, restated rules. Test compaction by asking whether a fresh agent given only the summary would repeat an earlier mistake.

## durable memory

| store | lifetime | holds |
| --- | --- | --- |
| window | a turn | working state |
| scratch file | a task | plan, findings, ids |
| session store | a session | checkpoints for resume |
| long-term memory | across sessions | preferences, invariants, project facts |

- One fact per entry, with date, source and an `expires_at` or review date. Supersede with an end date rather than overwrite, and show conflicts with both dates.
- Retrieve before planning; write after the decision.
- Never store secrets or personal data that is not needed.
- Memory is an injection path. An entry written from untrusted content persists and later reads like trusted instruction. Store facts, not directives, and record provenance so an entry can be revoked.

## failure behavior

No relevant chunk: say so, do not answer from general knowledge as if it were retrieved. Conflicting chunks: show both with dates, then ask or apply a stated policy. Chunk with no source: drop it.

## sources

- Anthropic Engineering, "Introducing Contextual Retrieval" (2024): 49% and 67% top-20 failure-rate reductions (5.7% to 2.9% to 1.9%), 50-100 token context, the small-knowledge-base advice.
- Anthropic Engineering, "Effective context engineering for AI agents" (2025): context as a finite attention budget, just-in-time retrieval, compaction, notes, subagents.
