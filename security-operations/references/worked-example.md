# worked example: reviewing an API for authorization flaws (real run)

Load when you review or test an API you are authorized to assess and want to see the method end to end. The target is a toy invoice API written for this exercise, with fictional data, run in a sandbox (Python 3.12.3, Flask). Nothing here touches a real system. Outputs are real.

## scope and authorization (first, always)

In a real engagement this section is a signed statement: assets, window, allowed techniques, exclusions, contact. Here the scope is "the toy app in this folder, test client only". Without a statement like that, stop at planning and passive review.

## the app and the model

Four routes: read an invoice, export an invoice, update your profile, admin stats. Trust boundary: the bearer token. Asset worth protecting: other users' invoices and the admin role. The threat model question for each route is "what can a user with a valid token do to data or privileges that are not theirs?"

## step 1: differential review (read before you send anything)

Compare sibling routes. `GET /api/invoices/<id>` loads the invoice through a helper that checks `owner == caller` and answers 404 otherwise. `GET /api/invoices/<id>/export` does `INVOICES.get(inv_id)` directly. The missing check is the one the sibling has. Separately, `PATCH /api/profile` does `profile.update(request_body)`, so any field the client sends is written, including `role`.

Two candidates, not findings yet: they become findings when reproduced.

## step 2: reproduce with the minimum number of requests

One control request, one finding request, recorded with timestamp-equivalent identifiers (status, body hash):

```
F1 control: user B GET /api/invoices/1        -> 404 sha256=e9639e3c4681
F1 finding: user B GET /api/invoices/1/export -> 200 sha256=2da6c8f2b3f6
            body={"format":"csv","invoice":{"amount_cents":120000,"customer":"Customer-A Ltd","id":1,"owner...
```

The control matters: it proves the denial exists elsewhere and that this route is the odd one out. One request is enough to prove object-level authorization is broken; enumerating ids 1 to 10,000 would add liability, not proof.

```
F2 before: user A GET   /api/admin/stats -> 403
F2 step  : user A PATCH /api/profile     -> 200  body={"name":"Alice","role":"admin"}
F2 after : user A GET   /api/admin/stats -> 200  body={"invoices":2,"total_cents":124500}
```

Three requests chain a low-privilege write into admin access. The admin route itself was written correctly; the flaw is that `role` was writable.

## step 3: the findings, written the way the skill prescribes

```
F1  title:    Broken object-level authorization on GET /api/invoices/{id}/export
    severity: high (any authenticated user reads any other user's invoice; reasoning: customer and amount data)
    repro:    1. sign in as B  2. GET /api/invoices/1/export  3. observe A's invoice  (from a clean session)
    evidence: F1 control and finding above, with body hashes
    fix:      load every invoice through the same owner-checked helper; answer 404 for "not yours"

F2  title:    Mass assignment on PATCH /api/profile allows privilege escalation to admin
    severity: high (any user becomes admin in one request; reasoning: unlocks admin routes)
    repro:    1. sign in as A  2. PATCH /api/profile {"role":"admin"}  3. GET /api/admin/stats
    evidence: F2 before, step, after above
    fix:      allowlist writable fields (name only); never take roles from the client
```

## step 4: retest means three things

Fixed means (a) the original request now fails, (b) the legitimate path still works, and (c) the class is closed, not just the payload.

```
F1: B GET /api/invoices/1/export -> 404; B GET /api/invoices/999/export -> 404 (indistinguishable from "not yours"); A GET /api/invoices/1/export -> 200
F2: A PATCH {"role":"admin","name":"Alice2"} then GET /api/admin/stats -> 403; A PATCH {"name":"Alice3"} -> name updated
variation: role, Role, is_admin, owner all rejected -> admin stats still 403
```

A fix that denies the original request and also locks the owner out would pass (a) and fail (b); the legitimate-path assertions catch that.

## step 5: the authorization matrix

Every route crossed with no token, another user's token, and the owner or admin, generated from the framework's route table. A route with no declared rule fails (deny by default).

```
matrix, vulnerable build: 4 routes, 1 failure(s): ["/api/invoices/<int:inv_id>/export: another user's token is not denied"]
matrix, fixed build:      4 routes, 0 failure(s)
Ran 7 tests ... OK
```

The matrix found F1 without being told where to look. It did **not** find F2: mass assignment is a field-level flaw on a route whose route-level rules were all fine. A review that relied only on the matrix would have missed the more severe finding.

## what to take from it

| lesson | evidence |
| --- | --- |
| differential review finds the missing check | export lacked what its sibling had |
| prove it with the smallest evidence, plus a control | one finding request and one control request |
| chained low-severity steps become a high-severity finding | writable role, then admin stats |
| retest has three parts | original denied, legitimate path intact, class closed |
| generated authorization matrices catch routes, not fields | F1 found, F2 not |
| write what a stranger can replay | repro from a clean session, evidence hashes |

## what this does not cover

Authentication flaws (token handling, reset flows), business-logic abuse (races on balances), injection, rate limiting, and anything operational. A toy app has no real deployment, logging or monitoring to assess. "No further findings" would only mean no further findings in these four routes with these three identities within this window.
