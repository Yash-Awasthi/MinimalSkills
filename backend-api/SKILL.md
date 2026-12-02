---
name: backend-api
description: "Design and change server-side APIs and persistence: REST/RPC contracts, error shapes, auth and sessions, authorization, database schema, indexes and migrations, queues and retries, idempotency, rate limits, webhooks, payments. Use for any task that adds or changes an endpoint, schema, migration, auth flow, background job or third-party integration on the server. Not for deploy and infrastructure (devops-cloud), client-side fetching (frontend-ui), or datasets and models (data-ml)."
---

# backend-api

Backend bugs are rarely syntax. They are missing authorization on the record, a write that is not safe to retry, a migration that locks a table, a webhook processed twice, a timeout that is longer than its caller's. Think about failure first, then write the happy path.

## route

- endpoint shape, status codes, errors, pagination, versioning -> references/api-design.md
- schema, queries, indexes, transactions, migrations -> references/databases.md
- sessions, tokens, authorization, passwords, secrets -> references/auth-secrets.md
- queues, retries, idempotency, timeouts, rate limits, shutdown -> references/reliability.md
- payments, webhooks, third-party APIs -> references/payments.md
- a tested webhook receiver with a measured concurrency failure -> references/worked-example.md
- how to test this skill itself -> evals/README.md

## rules that matter

1. **Priority: data integrity, then authorization, then latency.** The first two are not tradeable.
2. **The schema is the contract.** Validate at the boundary (reject unknown fields), then work with typed values. A cast like `as T` checks nothing about the data.
3. **Authorize the record, not the route.** Fetch by id, compare the owner or tenant, and return the same response for "not found" and "not yours" if the existence of the id is sensitive. The route check passes an id swap.
4. **Every write is safe to repeat.** Naturally idempotent, or guarded by an idempotency key, a unique constraint, or a conditional update. Networks retry; so do queues, webhooks and users.
5. **Do not write to two systems and hope.** A database write plus a queue publish can fail between the two. Use a transactional outbox (write the event row in the same transaction, publish from it), or make the consumer reconcile from the source of truth.
6. **Migrations are expand, then contract.** Add compatible, backfill in batches, deploy code that handles both, switch, and only then remove the old shape in a later release. Know which DDL takes a heavy lock on your database before running it on a large table.
7. **Retry only what is safe and transient.** 408, 429 and 5xx on idempotent operations, with backoff and jitter and a total deadline. 400, 401, 403, 404 and 422 are terminal; retrying them only adds load.
8. **Every timeout is shorter than its caller's.** Otherwise the caller gives up while the work continues unobserved. No outbound call without a timeout.
9. **No secret in code, logs, errors or responses.** Compare secrets and signatures in constant time. Error text for clients is a stable code plus a safe message, never a stack trace or SQL.
10. **Money is integer minor units plus a currency code.** The server derives amounts from its own price records, never from the client.
11. **Do not roll your own auth or crypto.** Use the platform's session or identity provider and a vetted library; keep the custom part to authorization rules.

## endpoint skeleton

```ts
export async function POST(req: Request) {
  const user = await requireUser(req);                       // 401
  const parsed = Body.safeParse(await req.json());           // 400, unknown fields rejected
  if (!parsed.success) return err("invalid_body", 400, parsed.error.issues);
  const res = await invoices.create({ ...parsed.data, ownerId: user.id }, idempotencyKey(req));
  return json(res, 201);
}
```

Order: authenticate, validate, authorize against the record, act, return. One error shape everywhere. Test the success path and every error branch.

## decide

| situation | do |
| --- | --- |
| breaking change | new version; old one gets a sunset date and headers |
| client retries a write | idempotency key with a stored response |
| work over a few seconds | accept with 202, process on a queue, expose status |
| third-party call in the request path | short timeout, circuit breaker, no unbounded retry |
| read-heavy, stable shape | cache with an explicit invalidation key |
| the error is the client's | 4xx with a code, never 500 |
| need to publish an event after a DB write | transactional outbox |
| schema change is destructive | ask for the migration plan; test up and down on a copy with production-sized data |
| auth model unclear | ask before implementing |
| payment or personal data in scope | confirm the compliance path |

## done means

- input validation, authorization against the record and error codes tested, including the deny paths (no token, expired token, another user's id, wrong scope)
- index exists for every new filter and sort, confirmed with `EXPLAIN`, not assumed
- migration runs forward (and back, or is marked one-way) on a copy; lock behavior considered
- a retried request produces one effect (test it twice: sequentially, and with simultaneous requests, because check-then-act code passes the first and fails the second)
- no secret in responses or logs: search before finishing
- report: endpoints and status codes changed, migration files with rollback, tests run with exit status, what was not verified
