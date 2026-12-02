# payments

Load for payment flows, webhooks, and third-party integrations. Money bugs are the expensive ones: be strict.

## flow

```
client -> your server creates payment intent from your own price record -> provider -> webhook -> server updates state -> client observes state
```

- The client sends a price or plan id, never an amount. The server derives amount and currency.
- The webhook, not the browser redirect, is the source of truth for "paid". A redirect can be skipped or forged.
- Store provider ids, your state, and the idempotency key for every create. Make state transitions explicit and one-directional where possible (created, authorized, captured, refunded).
- Use the provider's hosted fields or checkout so card data never touches your servers.

## receiving webhooks

```ts
const raw = await req.text();                                   // exact bytes, before any JSON parsing
const expected = hmacSha256Hex(secret, `${timestamp}.${raw}`);  // follow the provider's signing scheme
const a = Buffer.from(expected), b = Buffer.from(signature ?? "");
if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) return err("bad_signature", 401);
if (Math.abs(now() - timestamp) > 300) return err("stale", 400);   // replay window
const event = JSON.parse(raw);
if (await alreadyProcessed(event.id)) return ok();               // dedupe on event id
await enqueue(event);                                            // 2xx fast, work async
return ok();
```

- Verify against the raw body. Re-serialized JSON changes bytes and breaks the digest. Prefer the provider's SDK verifier; if you hand-roll, remember that Node's `crypto.timingSafeEqual` throws `ERR_CRYPTO_TIMING_SAFE_EQUAL_LENGTH` on unequal lengths (verified), so compare lengths first, while Python's `hmac.compare_digest` returns False for unequal-length bytes. A working, tested receiver is in worked-example.md.
- Reject timestamps that are too old or too far in the future (a symmetric window of about five minutes is a common default). A provider may send several `v1=` signatures while a secret is being rotated: accept if any matches any currently valid secret.
- Dedupe on the provider's event id, atomically with processing (insert the id under a unique constraint in the same transaction as the effect), not on a payload hash. "Check whether it exists, then process" is a race: it passes every sequential test and double-applies under concurrent delivery (measured in worked-example.md).
- Return 2xx quickly and process asynchronously; slow handlers cause retries and duplicates.
- Events can arrive out of order and late. Handle them by fetching current state from the provider when order matters, or by comparing versions.
- A handler failure goes to a dead-letter queue with the event id, never silently dropped.
- Reconcile on a schedule (provider ledger versus yours) and alert on drift. Webhooks are not guaranteed forever.

## sending webhooks (if you are the provider)

Sign payloads with a per-endpoint secret and timestamp, retry with backoff for days, let consumers replay, and protect your delivery workers from SSRF (block private and metadata address ranges, pin resolved IPs, limit redirects and response size).

## money

| rule | reason |
| --- | --- |
| integer minor units plus an explicit currency | floats lose cents; currencies differ in decimals (JPY 0, KWD 3) |
| no arithmetic on formatted strings | locale parsing bugs |
| state the rounding rule | half-up versus banker's changes totals |
| totals computed once, server side, stored | recomputation drifts after price changes |
| ledger entries are append-only, corrected by reversal | an audit trail you can trust |

## refunds and disputes

Refund against the provider's charge or payment id, never by recomputing amounts. Record the reason and the actor. Disputes have deadlines: put them on a queue with an alarm. Make partial refunds track the remaining refundable amount.

## failure modes

| case | handling |
| --- | --- |
| provider timeout on a charge | query by idempotency key before any retry; never blindly charge again |
| webhook arrives before your record exists | buffer and retry, then reconcile |
| duplicate or replayed webhook | idempotent handler |
| currency or amount mismatch | reject, alert, do not fulfill |
| test-mode key in production (or live key in test) | startup check that refuses to boot |
| fulfillment fails after payment succeeded | retry the fulfillment from stored state; never re-charge |

## third-party API integrations (general)

Read the provider's docs for auth, rate limits, pricing, idempotency and webhook signing before writing the client. Short timeouts, bounded retries on idempotent calls, a typed response parse at the boundary, one scoped key per integration kept server side, and a recorded failure path. Test with the provider's sandbox plus a replay of real failure cases (429, timeout, malformed body).

## review

Amount derived server side. Idempotency key on every create. Webhook signature verified on the raw body, timestamp checked, event deduped. Reconciliation job exists and has run. No card data in your systems, logs or traces.

## sources

- Stripe webhook documentation: header `t=<unix seconds>,v1=<hex>` (several `v1` during rotation), signed material `{t}.{raw body}`, HMAC-SHA256, default tolerance 5 minutes. Other providers differ, so read yours.
