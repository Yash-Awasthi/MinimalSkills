# workflows

Load for scheduled jobs, event-driven pipelines and visual or code-based automation builders (n8n, Zapier-style tools, cron, queue consumers).

## node roles

| node | role | rule |
| --- | --- | --- |
| trigger | webhook, schedule, event | one trigger per workflow, so the run log shows what fired it |
| fetch | HTTP call or connector | timeout, retry policy and credential scope set |
| transform | map or code | pure, no side effects, validates the shape |
| branch | condition | explicit default path; unknown values are surfaced, not swallowed |
| write | connector action | idempotent or guarded by a check |
| notify | chat or mail | recipients confirmed; avoid noisy per-item messages |

Keep workflows small and composable; shared logic in sub-workflows or functions. Route on typed fields, not free text.

## schedules

```yaml
schedule:
  cron: "0 */2 * * *"
  timezone: UTC
  overlap: skip        # skip | queue | replace
  catchup: false
```

- State the overlap policy. `queue` on a long job builds a backlog.
- Catch-up only for jobs that are idempotent and order independent.
- State the timezone; local-time schedules shift with daylight saving and can skip or double-run once a year.
- Add jitter to avoid every job firing on the hour.

## reliability

| failure | guard |
| --- | --- |
| partial write | checkpoint per item and resume |
| duplicate run | idempotency key per item |
| silent failure | alert on zero items processed and on a missed run |
| runaway loop | maximum items and maximum runtime |
| credential expiry | check expiry before the run and alert ahead |
| downstream outage | retry with backoff, then dead-letter with the payload |
| poison item | quarantine it; keep processing the rest |

Alert on absence: a job that stopped running looks exactly like one that succeeded. Keep a dead-letter store someone owns and reads.

## testing

1. Run with a fixture payload and assert the writes.
2. Force a failure at each node and assert the checkpoint and the alert.
3. Run twice with the same payload and assert one effect.
4. Time a full run against the schedule interval.
5. Test the unhappy shapes: empty input, a very large batch, malformed fields, expired credentials.

## cost and observability

Every run has a budget (items, calls, tokens or money). Log items processed, failures, duration and units per run. Retain run logs for as long as your audit and debugging needs require, and no longer than the data's retention rules allow. Make logs free of secrets and personal data.

## AI steps in a workflow

An LLM node is untrusted-input processing: validate its output against a schema, bound its tools and permissions, and keep humans in the loop for sends and spends. Use lookups and deterministic logic where exact answers exist; reserve models for fuzzy work. Generated media and large artifacts go to object storage and are referenced by URL, not embedded in workflow payloads.

## source control and environments

Export workflow definitions to the repository as reviewable files (one per workflow) with credentials referenced by name, never embedded. A workflow that exists only in a hosted UI cannot be reviewed, diffed, or restored. Separate development and production instances and credentials, and check which instance and base URL you are targeting before importing or running anything (credential ids and endpoints from one environment do not carry over). Pin the platform and node versions.
