# evidence

Load when writing a finding or handling artifacts from a test or review.

## confidence labels

| label | meaning | allowed claim |
| --- | --- | --- |
| observed | reproduced with a recorded request or run | present as fact |
| inferred | code path or configuration read, not executed | state the inference and the missing step |
| unverified | tool output only | candidate; no severity |

Confidence in extraction is not confidence in impact: a confirmed version with unknown reachability stays unknown, not high.

## record per action

Written as it happens, not reconstructed:

```
utc:     2026-03-04T11:22:31Z
source:  203.0.113.9
target:  https://app.example.com/api/v1/users/42
action:  GET with user B's token
result:  200; body contains user A's email
hash:    sha256 of the response body
```

A finding without a timestamp, target and hash cannot be replayed and gets disputed at the first pushback. Screenshots show the URL and a clock; a cropped screenshot is not evidence.

## finding shape

```
title:    IDOR on GET /api/v1/users/{id}
severity: high (reasoning: any authenticated user reads any user record)
impact:   what an attacker gains
repro:    1. sign in as B  2. GET /api/v1/users/42  3. observe A's data   (works from a clean session)
evidence: request.txt, response.txt, sha256
fix:      authorize the record against the caller, not just the route
```

Severity comes from impact and reachability, not the tool's label. The fix is a sentence a developer can act on; "improve authorization" is not one. Every finding names its evidence.

## redaction

- Credentials become placeholders (`<REDACTED-PASSWORD>`, `<TOKEN-A1>`); personal data is hashed or replaced, never pasted raw.
- Crop screenshots; check tabs, autocomplete and extensions for tokens; strip metadata (`exiftool -all= file.png`).
- Remove internal hostnames, client names and debug toolbars from images unless the report requires them.
- Keep originals in an encrypted store with access limits; share redacted copies. Delete at the end of the engagement per the agreement and record the deletion.

## reporting

- Executive summary: what an attacker could achieve, in a paragraph, without jargon.
- Findings by severity, each with repro and fix.
- Coverage: what was tested, what was not, and what blocked testing.
- Negative results with scope ("no injection found in 14 parameters across 3 endpoints as role X").
- Remediation guidance prioritized by effort and risk reduction, with quick wins separated.

## retest

Re-run the exact repro from the report with the same account type. Fixed means the original request now fails and the legitimate path still works. A fix that blocks one payload but not the class is partial; test one variation. Record the retest date and the build or commit tested.

## handoff and cleanup

Remove test accounts, tokens, uploaded files and any callbacks. Confirm kill dates executed. Hand the client the evidence they need to reproduce and the artifacts needed for their audit trail.
