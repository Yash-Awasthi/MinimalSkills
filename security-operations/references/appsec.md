# appsec

Load for authorized web, API and identity testing, and for secure code review of the same classes. Use OWASP guidance (Top 10, API Security Top 10, ASVS, Web Security Testing Guide) as the checklist; this file adds judgment.

## where the real bugs are

Scanners find injection and misconfiguration. The expensive findings are authorization and logic flaws, which need understanding of the application:

- **Broken object-level authorization (IDOR/BOLA)**: swap an identifier for another user's or tenant's and compare responses. The most common serious API bug.
- **Broken function-level authorization**: call an admin or privileged route with a lower-privilege token; try verb tampering.
- **Mass assignment**: send fields the UI never sends (`role`, `isAdmin`, `ownerId`).
- **Business logic**: skip steps in a workflow, replay, negative or fractional quantities, race conditions on balances, coupons and limits (parallel requests), price and currency manipulation.
- **Authentication flows**: reset, invite, OAuth callback and `state`, token lifetime and revocation, session fixation, MFA enforcement on every path.
- **Multi-tenancy**: tenant id taken from client input; cache keys without tenant; background jobs and exports crossing tenants.

## probe classes

| class | benign probe | signal |
| --- | --- | --- |
| injection (SQL, command, template) | a quote, a harmless arithmetic template such as `{{7*7}}` | error text, evaluated output, timing difference |
| XSS | an inert marker in each reflection point | reflected or stored unencoded in a dangerous context |
| SSRF | a URL pointing at a host you control | outbound request observed |
| path traversal | `../` sequences against a file parameter | content outside the intended directory |
| open redirect | redirect parameter to a domain you control | redirect to the foreign host |
| deserialization, XXE | harmless markers that prove parsing behavior | parser behavior differs |

One variable per request, so evidence is readable. Use the smallest proof of the class; do not extract data to prove injection. Prefer a controlled callback you own to prove SSRF rather than touching internal services.

## authentication and sessions

Enumerate the path: login, refresh, reset, invite, OAuth callback, logout, MFA. Check token storage, lifetime, rotation and revocation; signature and claim validation (algorithm pinned, `aud` and `iss` checked); cookie flags; CSRF defenses on state-changing requests. Password reset: user enumeration by response or timing, token entropy, single use, expiry. Rate limiting: measure the key (per IP only is bypassable) and the window.

## APIs

- Compare documentation to behavior: undocumented routes, old versions (which keep old bugs), debug endpoints.
- Authorization on every route and every object, including nested and bulk endpoints and exports.
- GraphQL: introspection exposure, query depth and cost limits, batching abuse, field-level authorization.
- File upload: type and content validation, storage location and served content type, size limits, processing libraries.
- Response data exposure: fields returned that the caller should not see.

## AI-enabled features

If the target embeds an LLM: prompt injection through any untrusted content it reads, tool permissions and confirmations, data the model can reach across tenants, output rendered as HTML or markdown with images or links (exfiltration channel), and whether secrets sit in prompts. See ai-agents-orchestration/references/ai-sec.md for the control model.

## triage questions

| question | if the answer is no |
| --- | --- |
| is the code path reachable in production | informational |
| is the deployed version actually affected | not a finding |
| does the payload survive the framework's output encoding | not a finding |
| is the data real or a fixture | state which |
| does an attacker need access they would not have | adjust severity for preconditions |

## secure code review

Authorization is best tested as a matrix: every route crossed with {no credentials, another user's credentials, the owner or an admin}, generated from the framework's route table so that a new route without a declared rule fails (deny by default). Run on a deliberately vulnerable build, such a matrix found a sibling route that skipped the ownership check its neighbor had (worked-example.md). It does not find field-level flaws such as mass assignment, which need their own tests (send fields the UI never sends and check what changed).

Trace untrusted input to sinks (queries, shell, file paths, templates, deserializers, redirects, HTML). Check authorization on the object at each handler. Look for secrets, weak crypto (home-made schemes, fast hashes for passwords, ECB, static IVs), unsafe defaults, and fail-open error handling. Review dependencies and build config. Differential review: compare a changed handler with its sibling; the missing check is usually one the sibling has.

## evidence per finding

Request line, headers, body, response status and body, timestamp, account role used. Reproduce twice, from a clean session. Attach the smallest payload that works.
