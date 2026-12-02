# reliability

Load for queues, retries, idempotency, timeouts, rate limits and shutdown.

## retries

| outcome | retry |
| --- | --- |
| 408, 429, 502, 503, 504 | yes, honoring `Retry-After` |
| other 5xx | maybe, only if the operation is idempotent |
| 400, 401, 403, 404, 422 | never; fix the request |
| timeout | only if idempotent (the first attempt may have succeeded) |
| connection reset before the request was sent | yes |

Exponential backoff with full jitter, a cap, a small attempt count (about 3) and a total deadline. Retry at one layer only; retries at every layer multiply (3 x 3 x 3 = 27 attempts). Retries during an outage amplify it, so pair them with a circuit breaker or a retry budget.

```ts
const delay = Math.random() * Math.min(30_000, 200 * 2 ** attempt);
```

## idempotency

- Client-supplied key stored with the response, bounded window, atomic reservation (insert-or-fail on a unique key) so concurrent duplicates do not both run.
- Server-side dedupe on a natural key (provider event id, `(user_id, day)`) when the client cannot send a key.
- Test: send the same request twice and assert one row, one charge, one email.

## queues and jobs

- Delivery is at-least-once. Make consumers idempotent: record `(queue, message_id)` or the business key under a unique constraint in the same transaction as the effect.
- Visibility or ack timeout longer than the p99 handler time, or a second worker takes the same job. Heartbeat or extend for long jobs.
- Dead-letter queue with an alert and an owner. A DLQ nobody reads is a silent outage. Keep the payload and the error.
- Version the message schema; consumers tolerate fields they do not know. Deploy consumers before producers when adding fields.
- Poison messages must not block the queue: bound retries, then dead-letter.
- Order is not guaranteed unless you partition by key; design for out-of-order delivery (version numbers, last-write-wins by event time, or fetch current state).
- Monitor queue depth, age of the oldest message and consumer lag, not just handler latency.

## the outbox pattern

To change state and publish an event reliably: in one transaction, update the business tables and insert an event row into an outbox table. A separate relay reads the outbox, publishes, and marks rows sent (at least once; consumers dedupe). This replaces fragile dual writes.

## backpressure and protection

- Bound every queue, pool and concurrency. Reject with 429 or 503 when saturated instead of growing memory.
- Circuit breaker on third-party calls: open after repeated failures, half-open probes, fail fast with a fallback or clear error.
- Bulkheads: separate pools or queues so one slow dependency cannot exhaust shared capacity.
- Timeouts everywhere; shed load before latency collapses.

## timeouts

| hop | starting point |
| --- | --- |
| client to API | 10-30s depending on the operation |
| API to database | statement timeout of a few seconds; connect timeout shorter |
| API to third party | shorter than the client timeout |
| job handler | under the visibility timeout |

Rule: every timeout is shorter than its caller's. Defaults like "no timeout" in HTTP clients are production incidents waiting.

## rate limits

Per credential and route class; sliding window or token bucket; store counters in Redis or the database; return `Retry-After` and remaining-budget headers. Protect expensive endpoints more strictly than cheap ones.

## scheduled work

Every cron or scheduled job has an owner, a runtime budget, overlap protection (a lock), a failure alert and a last-success check. A silent job that stopped running is an outage. One write path per entity where possible; extra writers (admin scripts, migrations, jobs) are how state diverges.

## graceful shutdown

1. Stop accepting new work (fail readiness).
2. Drain in-flight requests with a deadline.
3. Finish or hand back queue messages; commit offsets.
4. Close pools and flush logs.

A process killed without draining loses in-flight work and duplicates the rest once redelivered.

## observability

Structured logs with a request id propagated across hops; metrics for rate, errors and duration per route (and queue depth); traces across service boundaries. Alert on symptoms users feel (error rate, latency, backlog age), not only on causes. Never log secrets or full payloads containing personal data.
