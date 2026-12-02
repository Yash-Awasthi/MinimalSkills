# worked example: a naive client and a disciplined client against a faulty paid API (measured)

Load when you wire a client to a third-party API that costs money, rate-limits you, and sometimes loses responses. Everything below ran in a sandbox (Python 3.12.3, standard library) against a **deterministic fake API** I wrote for this exercise (`evals/worked-example-src/fake_api.py`). Faults are counter-based, so every run is identical. Stated assumptions: the fake bills one unit for every processed request (including one whose response is lost), bills a 429 nothing, and bills an idempotent replay nothing. Real providers differ; read yours.

## the fake API

- `POST /v1/orders` commits the order, then **loses the response (HTTP 500) on the first attempt for each order**. It honors `Idempotency-Key`: the same key with the same body returns the stored response; the same key with a different body returns 422 (the behavior the IETF draft describes).
- `GET /v1/usage` answers 429 with `Retry-After: 2` on every fourth GET.
- `GET /v1/slow` takes 0.6 s.

## the tempting client

```python
def naive_create(base, order):
    for _ in range(5):                                  # retry everything, immediately, no key
        try:
            status, _, body = http("POST", f"{base}/v1/orders", order)
            if status == 200: return body
        except Exception: pass
    raise RuntimeError("gave up")
```

## the disciplined client, in one list

Timeout on every call; retry only 429, 5xx and timeouts, and only when the call is safe to repeat (an idempotent method, or a write carrying an idempotency key); full-jitter backoff that never waits less than `Retry-After`; a total deadline; no retry of 400, 401, 403, 404 or 422; a unit ceiling that stops the run and reports; a dry-run mode that makes no requests; a response parsed at the boundary; and a stable idempotency key derived from the order's natural key, so a restarted process reuses it.

## results

```
naive : 5 logical orders -> 10 records, 10 requests, 10 units
robust: 5 logical orders ->  5 records, 10 requests,  5 units, retries slept [0.01, 0.01, 0.01, 0.17, 0.08]
429s  : 8 successful GETs, delays requested [2.0, 2.0]
budget: ceiling 6 -> 3 orders completed, units spent 6, stopped: ceiling 6 units reached
Ran 9 tests ... OK        (5 repeated runs: 0 failures)
```

| behavior | naive | disciplined |
| --- | --- | --- |
| records created for 5 logical orders | **10** (every order duplicated) | 5 |
| units billed | **10** | 5 |
| requests sent | 10 | 10 (same traffic, no duplicate effect) |
| response to a 429 with `Retry-After: 2` | would hammer again at once | waited at least 2.0 s both times (recorded) |
| unbounded loop of 20 orders at a ceiling of 6 | runs to the end | completes 3 orders, stops, says why |

The naive client's failure is the cruel kind: each lost response looks like a failure, so it retries a request that had already succeeded and creates the order again. There is no error and the totals look plausible. The disciplined client sent the same ten requests; the idempotency key made the second request of each pair a replay that the server answers from its stored response, so there is one record and one billed unit per order. Retrying was never the problem; retrying without a key was.

## the other behaviors, each tested

- A malformed order is rejected with 400 and **one request is sent**, not four.
- A write without a key that gets a 5xx is **not** blindly retried: the client raises, and exactly one record exists (the unknown outcome is surfaced instead of being doubled).
- The same key with a different body is rejected with 422 and raised, not retried.
- A slow endpoint under a 0.2 s client timeout is retried three times with waits between the four attempts and none after the last, then the client gives up.
- `dry_run=True` makes zero requests and returns an estimate.

## what to take from it

| lesson | evidence |
| --- | --- |
| retries without an idempotency key duplicate effects and double the bill | 10 records and 10 units for 5 orders |
| an idempotency key makes the same traffic safe | 5 records and 5 units from the same 10 requests |
| honoring `Retry-After` is a floor under your own backoff | delays of exactly 2.0 s |
| a ceiling is a feature of the client, not a hope | stopped at 6 units and reported the reason |
| 4xx means stop | one request for a 400 |
| the client-side ceiling should be conservative | it counts every processed request, including replays the server did not bill, so it stops early rather than late |

## what this does not cover

Real billing rules, real rate-limit headers (some providers use their own names), webhook delivery, pagination, partial failures in bulk calls, OAuth refresh, and content from the other system acting as instructions to an agent (that is a prompt-injection control, covered in saas-automation.md and ../../ai-agents-orchestration/references/ai-sec.md, not something this deterministic client can demonstrate). The `Idempotency-Key` header is an IETF Internet-Draft, not an RFC; providers implement their own variants.
