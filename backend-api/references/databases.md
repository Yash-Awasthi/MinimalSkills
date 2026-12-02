# databases

Load for schema design, queries, indexes, transactions and migrations. Examples are Postgres; check your engine's lock and DDL behavior before assuming it is the same.

## schema

```sql
create table invoices (
  id           uuid primary key default gen_random_uuid(),
  owner_id     uuid not null references users(id),
  amount_cents bigint not null check (amount_cents > 0),
  currency     char(3) not null,
  status       text not null default 'draft' check (status in ('draft','open','paid','void')),
  created_at   timestamptz not null default now()
);
create index invoices_owner_created on invoices (owner_id, created_at desc);
```

- Constraints live in the database: not null, foreign keys, checks, unique. Application validation is a convenience; the database is the last line.
- Money as integer minor units (or `numeric`), with currency. Never float.
- `timestamptz`, store UTC. Time-ordered ids (UUIDv7, ULID) improve insert locality over random UUIDs on big tables.
- Soft delete only when restore is a product requirement; then every query and unique index must account for it (partial indexes).
- Model state with a constrained column or enum plus legal-transition checks in code and tests.

## indexes

| query shape | index |
| --- | --- |
| `where owner_id = ?` | `(owner_id)` |
| `where owner_id = ? order by created_at desc` | `(owner_id, created_at desc)` |
| `where lower(email) = ?` | expression index on `lower(email)` |
| `where tags @> ?` (jsonb or array) | GIN |
| `where a = ? and b > ?` | `(a, b)` equality columns first, range last |

A composite index serves its leftmost prefix. Unused indexes cost writes and space; check usage statistics before adding more. Foreign key columns usually need an index for deletes and joins.

## verify queries

```sql
explain (analyze, buffers) select * from invoices where owner_id = $1 order by created_at desc limit 50;
```

Look for a sequential scan on a large table, many rows removed by filter, sorts that an index could serve, and estimate versus actual rows off by more than 10x (stale statistics: `analyze`). Test with production-sized data; plans on tiny tables lie. No `select *` in application code.

## N+1

Fetch related rows in one query (`where id = any($1)` or a join) rather than a query per row. ORMs hide this; log query counts per request in tests.

## pagination and counts

Keyset (cursor) pagination for large lists. `count(*)` over a big table is slow in MVCC databases; use a maintained counter, an estimate, or drop the exact total.

## transactions

- Keep them short and free of network calls: a third-party call inside a transaction holds locks for its entire timeout.
- State the isolation level the use case needs. Under the default, read-modify-write can lose updates; use `select ... for update`, a conditional update (`update ... where version = ?`), or serializable with retries.
- Retry serialization failures and deadlocks with bounded backoff.
- Lock rows in a consistent order to avoid deadlocks.
- Dual writes (database plus queue or cache) need an outbox or a reconciliation job (reliability.md).

## migrations

Every migration must be safe to run while the old code is still serving.

- Add a column nullable (a constant default is cheap on modern Postgres), backfill in batches with pauses, deploy code that writes both, then enforce.
- To add `NOT NULL` to a large table without a long scan under an exclusive lock (PostgreSQL 12 and later):

```sql
ALTER TABLE orders ADD CONSTRAINT orders_customer_nn CHECK (customer_id IS NOT NULL) NOT VALID;  -- instant
ALTER TABLE orders VALIDATE CONSTRAINT orders_customer_nn;                                      -- scans, does not block writes
ALTER TABLE orders ALTER COLUMN customer_id SET NOT NULL;                                       -- skips the scan: a valid CHECK proves it
ALTER TABLE orders DROP CONSTRAINT orders_customer_nn;                                          -- separate, later statement
```

  The optimization only applies if the valid CHECK still exists when `SET NOT NULL` runs, so do not drop it in the same command or before. `SET NOT NULL` still takes a brief exclusive lock, so set `lock_timeout`. PostgreSQL 18 is reported to add `NOT VALID` not-null constraints directly; check its release notes. Foreign keys use the same idea (`NOT VALID`, then `VALIDATE`).
- `create index concurrently` (not inside a transaction block). Set `lock_timeout` so a blocked DDL fails fast instead of queuing behind a long transaction and blocking all traffic behind it.
- Never rename or retype in place: add the new column, dual-write, backfill, move readers, drop in a later release.
- Reversible, or explicitly marked one-way with a snapshot. Run up and down on a copy with realistic volume. Estimate duration from that run, and label it an estimate.
- Schema changes that code depends on ship in the same PR as that code, with the compatibility order stated.

## engine fit

| engine | good for | watch |
| --- | --- | --- |
| Postgres | default relational store; jsonb for sparse fields | connection pool limits, bloat and vacuum, long transactions |
| MySQL | existing schemas and replication setups | implicit casts, DDL locking differences |
| Redis | cache, counters, rate limits, short-lived locks | not the source of truth for money or auth state; set the eviction policy; TTL discipline; namespace by tenant |
| document stores | records whose shape varies | unbounded arrays, no joins, consistency boundaries |

Use a connection pooler or bounded pool; many serverless instances can exhaust database connections.

## review

Every new query has an index plan. Migration lock and duration considered. Constraints expressed in the schema. No unbounded query reachable from a request.

## sources

- PostgreSQL 12 release notes: `ALTER TABLE ... SET NOT NULL` avoids the table scan when existing constraints prove no nulls. PostgreSQL docs discussion (2025) on the "not dropped in the same command" condition and on PG 18's native `NOT VALID` not-null.
