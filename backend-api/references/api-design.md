# api-design

Load when shaping or changing an HTTP or RPC contract.

## resource shape

```
GET    /v1/invoices?cursor=abc&limit=50
POST   /v1/invoices
GET    /v1/invoices/{id}
PATCH  /v1/invoices/{id}
POST   /v1/invoices/{id}/void       # a state transition is a sub-resource action
```

Nouns in the path, verbs in the method. Plural collections. Opaque ids, not sequential integers, in a public API (sequential ids leak volume and invite enumeration). Filters are query parameters. Consistent casing and naming across the whole API; match the existing style before adding a new one.

## status codes

| code | use |
| --- | --- |
| 200 / 201 / 204 | success / created (with `Location`) / no content |
| 202 | accepted, async work queued; give a status URL |
| 400 | malformed input |
| 401 | missing or invalid credentials |
| 403 | authenticated but not allowed |
| 404 | not found, or deliberately hidden from this caller |
| 409 | conflict: duplicate, stale version, invalid state transition |
| 422 | well-formed but semantically invalid (pick 400 or 422 for validation and stay consistent) |
| 429 | rate limited, with `Retry-After` |
| 5xx | the server's fault, never a validation error |

## errors

One shape everywhere; clients branch on `code`, never on `message`. RFC 9457 `application/problem+json` is a good default if no convention exists.

```json
{ "error": { "code": "invoice_already_void", "message": "Invoice 42 is already void.", "request_id": "req_8f2", "details": [] } }
```

Messages are for developers and never leak internals. Include a request id that appears in your logs.

## pagination

Cursor pagination: stable under inserts and constant-cost deep in the list. Offset drifts and degrades. Cursors are opaque, signed or at least unguessable, and the sort must be total (add the id as a tiebreaker).

```json
{ "data": [], "next_cursor": "eyJpZCI6NDJ9", "has_more": true }
```

Set a default and a maximum page size. Never return unbounded lists.

## versioning and compatibility

Additive changes are safe: new optional field, new endpoint. Breaking: removed or renamed field, type change, new required field, changed default or semantics, a new enum value that clients may not handle (document that clients must tolerate unknown values). Version in the path or a header, announce deprecation with `Deprecation` and `Sunset` headers, keep the window you promised, and watch usage of the old version before removing it.

## idempotency

```
POST /v1/payments
Idempotency-Key: 7c1f...
```

Store the key with the response for a bounded window (commonly 24 hours). A replay returns the stored response. The same key with a different body is an error: the IETF draft for the header (still an Internet-Draft, not an RFC) says 422, and a missing required key should get 400; providers vary, so document yours. Scope keys per client or account. Make the key reservation atomic so two concurrent requests with the same key do not both execute.

## concurrency control

For read-modify-write from clients, use ETags with `If-Match` or a version field; return 412 or 409 on mismatch so lost updates become visible.

## rate limiting and abuse

Limit per credential and per route class, return remaining budget headers and `Retry-After`. Sliding window or token bucket avoids boundary bursts. Add request size limits and per-request cost caps (page size, query complexity) as well as request counts.

## docs and contracts

Generate OpenAPI from the schema (or the schema from OpenAPI), never hand-maintain both. Examples in the spec are executed in CI. Generate clients from the spec so they cannot drift. Lint the spec (operation ids, error schemas, examples).

## review

Every endpoint has a written authorization decision. Every error branch has a code and a test. No field exists without a consumer. Responses expose only what the caller may see (no accidental `passwordHash`, internal ids or flags).
