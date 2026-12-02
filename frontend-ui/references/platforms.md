# platforms

Load when choosing a delivery mode, targeting a non-browser surface, or setting security headers and deploy checks.

## choose

| target | typical stack | trade |
| --- | --- | --- |
| content site, SEO matters | static or incremental generation | personalization needs client or edge logic |
| authenticated app, dashboard | server rendering with client islands | server cost, session handling |
| internal tool | SPA | empty first paint, simpler hosting |
| desktop app | Electron, Tauri | bundle size, update channel, native API access |
| mobile app from web code | Capacitor, or a native-first stack (React Native, Expo) | store review, native modules, platform feel |
| installable offline-capable web app | PWA | caching complexity, limited platform APIs |

Pick the simplest delivery mode that meets the SEO, latency and interactivity needs; decide per route where the framework allows.

## static and SPA hosting

- SPA fallback: rewrite unknown paths to `index.html`, but not asset paths.
- Hashed assets cached for a year with `immutable`; `index.html` revalidated.
- Set the base path in the bundler or router configuration, not by string replacement.

## server rendering

- Sessions in HttpOnly, Secure, SameSite cookies; never tokens in `localStorage`.
- Stream the shell and slow parts; cache static fragments; mark personalized responses `private, no-store`.
- Per-request state must not live in module scope (it leaks across users).

## edge and serverless

The runtime may lack Node APIs, have bundle-size, memory and CPU-time limits, and cold starts. Read the platform's current limits rather than relying on remembered numbers. Keep bundles small, avoid heavy initialization, and keep long work off the request path.

## desktop shells

Electron: `contextIsolation: true`, `nodeIntegration: false`, expose a minimal typed API from a preload script, validate every IPC message, never load remote content into a window with Node access, sandbox renderers. Tauri: restrict the allowlist or capabilities to what is needed. Both: signed, staged updates with a rollback path; filesystem access scoped to user-chosen paths; secrets in the OS keychain, never the app bundle; permissions requested at use. Native UI toolkits (Avalonia, Makepad and similar) follow their own docs; do not transplant web patterns.

## mobile shells

Use safe-area insets (`env(safe-area-inset-*)`), `dvh` for viewport height, touch target sizes of 44px or more, and no hover-only interactions. Test on real devices; resized desktop windows miss keyboard overlap, scroll physics and notches.

## PWA

A service worker caches the app shell with a versioned cache name and an update flow (prompt or controlled `skipWaiting`). Do not cache authenticated API responses by default. Provide a manifest, icons and offline fallback. A bad service worker can strand users on a broken version, so ship a kill path.

## security headers

```
content-security-policy: default-src 'self'; script-src 'self' 'nonce-<per-response>'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'self'
strict-transport-security: max-age=31536000; includeSubDomains
x-content-type-options: nosniff
referrer-policy: strict-origin-when-cross-origin
permissions-policy: camera=(), microphone=(), geolocation=()
```

A CSP with `unsafe-inline` or `unsafe-eval` offers little XSS protection; use nonces or hashes. Roll out with `Content-Security-Policy-Report-Only` first. Add HSTS preload only when every subdomain is HTTPS. Set `X-Frame-Options` or `frame-ancestors` to prevent clickjacking. Subresource integrity for third-party scripts you cannot self-host.

## deploy check

```bash
curl -sI https://example.com | grep -iE "content-type|cache-control|content-security-policy|strict-transport"
```

Confirm the right content types and cache headers, then load the page in a browser: a 200 on `/` does not prove the app rendered. Check the console and a real user flow after each deploy.
