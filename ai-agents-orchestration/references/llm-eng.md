# llm-eng

Load for prompts, structured output, tool schemas, caching, sampling and cost.

## prompting frontier models

- Be direct and specific about the task, audience, constraints and what "done" looks like. A capable model with a clear brief beats a clever prompt with vague aims.
- Give the reason behind a rule. The model generalizes from the why; a bare rule gets applied rigidly or not at all.
- Say what to do, not only what to avoid. Skip shouting (CRITICAL, NEVER, ALWAYS): current models are responsive enough that emphatic language over-triggers.
- Use delimiters (XML-style tags work well) to separate instructions, evidence and examples. Label evidence as data.
- Examples teach format and style, not facts; a fact inside an example gets copied as true. Make them diverse and few.
- Test each rule: if you cannot tell from the output whether it was followed, move it into a validator.
- Reasoning: use the provider's thinking or effort control rather than begging for "step by step" in the text. Raise effort for hard multi-step problems, lower it for extraction and routing. Measure quality against latency and cost.
- Prompts are code: version them, review them, and evaluate every change (see evals.md in this folder). Re-test after a model change; prompts tuned for an older model often contain workarounds the new one does not need.

## structured output

- Prefer the provider's native schema-constrained output (strict tool use or JSON schema mode) where available; it guarantees shape. It does not guarantee meaning, so still validate ranges, enums, cross-field rules and references.
- Define the schema first; a field it cannot express will fail at parse time, not in the consumer.
- On validation failure: one repair attempt that includes the validation error, then fail loudly. Never regex a model's JSON; never `eval` it.
- Stream events, not partial JSON. Validate on completion.

## tool schemas

```json
{
  "name": "search_invoices",
  "description": "Find invoices by status and date range. Returns up to 50 rows, newest first, as {id, customer, amount_cents, status}. Use get_invoice for line items.",
  "input_schema": {
    "type": "object",
    "properties": {
      "status": {"enum": ["open", "paid", "void"]},
      "since": {"type": "string", "format": "date", "description": "inclusive, UTC"},
      "response_format": {"enum": ["concise", "detailed"], "default": "concise"}
    },
    "required": ["status"]
  }
}
```

- Describe a tool as you would to a new teammate: what it returns, when to use it versus its neighbors, limits, units, and formats.
- Consolidate: one `schedule_event` beats `list_users` + `list_events` + `create_event` when the model usually needs all three. Fewer, more capable tools cause fewer selection errors.
- Return meaning, not plumbing: names instead of opaque UUIDs where the model must reason about them, while keeping an id for follow-up calls.
- Token-efficient output: sensible defaults for pagination, filtering and truncation, and a `concise` mode. Truncation messages say how to narrow the query.
- Errors teach: `{"error":"unknown status 'paid '; valid: open, paid, void"}`, not a stack trace.
- Enums over free text. Namespace related tools (`crm_search`, `crm_update`). Read tools and write tools are separate, and writes need confirmation.
- Tune tools with the eval set: look at transcripts for repeated misuse, then change the tool, not the prompt.

## sampling

Quality problems are fixed in the prompt, tools and context, not by sampling knobs. The rules differ by model generation and change often: early extended-thinking docs said thinking was incompatible with `temperature`, `top_p` and `top_k`; the Claude 4.x generation rejects requests that set both `temperature` and `top_p`; and one routing provider's migration notes say the newest Claude generation ignores all three and uses adaptive thinking with effort levels instead of token budgets. Treat that last point as reported, not verified here. Rule: read the target model's current API docs before setting any sampling or thinking parameter, and never send parameters you did not choose. Where settable: low for extraction and classification, higher only where variety is the point. Control reasoning depth with the provider's effort or thinking setting, and measure the quality, latency and cost trade-off on your evals.

## caching and cost

- Provider prompt caching is the largest single cost lever for agents and repeated prefixes. Put stable content first, keep serialization deterministic (sorted keys, no timestamps or request ids in the prefix), do not reorder or edit earlier turns, and do not change the tool list mid-run. Check cache-read tokens in usage; a 0% hit rate is a bug.
- Measure tokens and dollars per completed task, including retries, tool loops and subagents. Per-call numbers hide the real cost.
- Output tokens usually cost more than input and add latency; cap tool-output size and ask for concise formats.
- Route by difficulty only with evidence: a smaller model for easy cases is valid when the eval shows no regression on those cases. Escalate on low confidence or validation failure.
- Batch endpoints for offline work. Treat any price table as stale; reconcile against the invoice.

## streaming and failure handling

Stream tokens to the user, validate at completion, cancel the upstream request on abort (a dangling stream keeps billing).

| failure | action |
| --- | --- |
| 429 | backoff with jitter, honor retry-after, resume from checkpoint |
| 5xx / timeout | retry twice with jitter, then fail loudly |
| context overflow | compact or drop the oldest low-value content; never truncate mid-instruction |
| refusal | surface it; do not silently rewrite the prompt to evade it |
| invalid output | one repair with the error text, then fail |

## secrets

Keys live in the environment or a secret store, never in a prompt, log, fixture or client bundle. Redact provider errors before logging; they can echo the request.

## sources

- Anthropic docs, extended thinking (thinking incompatible with temperature, top_p, top_k modifications) and the Claude 4 migration guide (use only one of temperature or top_p).
- OpenRouter model-migration notes for Claude 5 Sonnet (sampling parameters ignored, adaptive-only thinking, effort levels): a secondary source, confirm against Anthropic's docs.
- Anthropic Engineering, "Writing effective tools for agents" (2025): consolidate tools, token-efficient responses, descriptions as onboarding, tune tools with evals.
