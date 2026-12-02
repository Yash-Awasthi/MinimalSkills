# auth-secrets

Load for sessions, tokens, authorization, passwords and secrets.

## authenticate with proven parts

Use the framework's session handling or a vetted identity provider and library. Passkeys (WebAuthn) or an IdP with MFA beat passwords where available. Spend your effort on authorization, which no library can know.

| need | choice |
| --- | --- |
| first-party browser app | server-side session in an HttpOnly cookie |
| first-party mobile app | short-lived access token plus rotating refresh token in platform secure storage |
| third-party API access | OAuth 2.x with scopes, or scoped API keys |
| service to service | workload identity or mTLS, not a shared long-lived key |

Cookies: `HttpOnly; Secure; SameSite=Lax; Path=/`. `SameSite=None` needs `Secure` and a CSRF defense. State-changing requests need CSRF protection (SameSite plus token or origin check). Never store tokens in `localStorage` for browser apps.

## tokens (JWT or opaque)

- Prefer opaque server-side sessions when you can: they revoke instantly. JWTs cannot be revoked before expiry without extra state, so keep them short (about 5-15 minutes).
- Validate everything: signature with a pinned algorithm (never trust the token's `alg`, never accept `none`), `exp`, `nbf`, `iss`, `aud`.
- Refresh tokens: long-lived, stored hashed, rotated on use with reuse detection (a reused old token revokes the family).
- Revoke on password change, role change, logout everywhere and suspected compromise.

## authorization

```ts
const invoice = await db.invoice.findUnique({ where: { id } });
if (!invoice || invoice.ownerId !== user.id) return err("not_found", 404);
```

- Check the record, not just the route: scope or role on the handler, ownership on the row.
- Deny by default; a new endpoint starts closed. Centralize policy so rules are not scattered across handlers.
- Tenant id comes from the session, never from the request body, and is in every query. Where the database supports it, add row-level security as a second layer.
- Prevent mass assignment: allowlist writable fields instead of spreading the request body into a model.
- 403 reveals the resource exists; 404 does not. Pick per sensitivity and stay consistent.
- Test the deny paths: no token, expired token, another user's token, wrong scope, another tenant's id.

## passwords

Argon2id for new systems. OWASP's current minimum is 19 MiB of memory, 2 iterations, parallelism 1 (`m=19456,t=2,p=1`); RFC 9106 gives stronger recommendations where memory allows (for example `t=3, p=4, m=64 MiB` when 2 GiB is not available). Raise the cost until a login hash takes noticeable but acceptable time (OWASP suggests under about a second) and re-benchmark on production hardware; an unbounded cost is a denial-of-service lever, so also rate limit logins. If Argon2id is unavailable: bcrypt with cost 10 or more as the OWASP floor (12 is a common choice), mind its 72-byte input limit (reject or pre-hash longer input; some libraries silently truncate, newer ones raise); PBKDF2-HMAC-SHA-256 with 600,000 or more iterations if FIPS is required. Salt is per user and built into these. Never a fast hash like SHA-256 alone, never a homemade scheme. Re-hash with stronger parameters when a user next signs in. Check new passwords against breach lists; do not force arbitrary composition rules.

Account recovery is an attack surface: single-use, short-lived, hashed reset tokens; invalidate sessions on use; do not reveal whether an account exists; rate limit by account and by IP.

## secrets

| place | allowed |
| --- | --- |
| secret manager injected at runtime | yes |
| environment variable populated from the manager | yes |
| repo, image layer, log, error message, client bundle | never |

- One secret per environment and service so one leak does not revoke everything.
- On exposure: rotate first, purge and investigate second.
- Search before committing (`sk-`, `ghp_`, `AKIA`, `BEGIN PRIVATE KEY`) and use a secret scanner in CI.
- Compare secrets, signatures and tokens in constant time. Do not log request bodies or headers wholesale.

## failure handling

| case | response |
| --- | --- |
| unknown user vs wrong password | identical message and similar timing |
| expired token | 401 `token_expired`; client refreshes once |
| insufficient scope | 403, no detail about the resource |
| repeated failures | rate limit or exponential delay by account and IP, logged and alerted |

## review

A table lists every route and its auth rule. No secret in any log line, including error paths. Deny-path tests exist. A catch-all `try/except` around an authorization check fails open; auth failures must fail closed.

## sources

- OWASP Password Storage Cheat Sheet (Argon2id 19 MiB / t=2 / p=1 minimum; bcrypt cost 10+ and 72-byte limit; PBKDF2 600,000+ for FIPS). Note that earlier versions of the cheat sheet gave different numbers, so check the current one.
- RFC 9106 (Argon2) parameter recommendations.
