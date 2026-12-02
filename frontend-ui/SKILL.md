---
name: frontend-ui
description: "Build and fix web UI that works, is accessible and is fast: component structure, server vs client rendering, state and data fetching, forms and validation, error and loading states, Core Web Vitals, SEO, security headers, responsive layout and the overflow check, and delivery targets (static, SPA, SSR, edge, desktop and mobile shells). Examples lean on React and Next.js; principles apply to any framework. Use for any task that builds, changes, debugs or reviews front-end code. Not for visual direction and design systems (design-ux, frontend-design) or server endpoints (backend-api)."
---

# frontend-ui

Frontend bugs are mostly state bugs, missing states, accessibility gaps and layout failures that only show in a real browser. A model editing source cannot see any of them. So: build the real thing, run it in a browser, and look at it.

## route

- component structure, routing, server vs client, hydration -> references/react-next.md
- data fetching, caching, mutations, forms, error handling -> references/state-data.md
- Core Web Vitals, bundle size, images, fonts, SEO, metadata -> references/perf-seo.md
- tokens, theming, layout mechanics, accessibility, browser verification -> references/design-tokens.md
- static vs SPA vs SSR vs edge, desktop and mobile shells, security headers -> references/platforms.md
- a real audit of a defective page and its fix, with screenshots, and the audit tool's own bug -> references/worked-example.md
- the rendered-page audit tool -> scripts/page_audit.py
- how to test this skill itself -> evals/README.md

## rules that matter

1. **Priority: correct state, then accessibility, then performance.** A fast page showing stale or wrong data is a defect; a page a keyboard user cannot operate is broken.
2. **One owner per piece of state.** Server data lives in the server-state layer (framework data loading or a query cache), URL state in the URL, form drafts in the form, UI-only state in the nearest component. Never mirror server data into a second store.
3. **Derive, do not sync.** Anything computable from props or state is computed during render. `useEffect` is for synchronizing with things outside React (subscriptions, timers, browser APIs, imperative widgets), not for copying props into state, resetting state on prop change (use a key), or chaining state updates. Most effect bugs are derived-state bugs.
4. **Every async view has four states**: loading, empty, error, success, and the long-content state. A view with three is unfinished.
5. **Parse at the boundary.** Validate untrusted data (API responses, form input, URL params, storage) with a schema; the parsed type is the only shape downstream. A cast is not validation.
6. **Never trust the client; never trust the server's text.** Do not render raw `error.message` or server strings; map codes to messages. User content goes through text rendering or an allowlist sanitizer, never `innerHTML` or `dangerouslySetInnerHTML`. A privileged secret never reaches the browser (public env prefixes such as `NEXT_PUBLIC_` are public).
7. **Server entry points are public endpoints.** Route handlers, server actions and RPC procedures are callable by anyone; each authenticates and authorizes itself. Hiding a button is not access control.
8. **Semantics first.** Use native elements (`button`, `a`, `label`, `dialog`, `details`) before ARIA; ARIA fixes what native elements cannot express. Keyboard operability and visible focus are part of "works".
9. **Reserve space.** Images and embeds have dimensions; async content has placeholders; fonts have metric-matched fallbacks. Layout shift is a bug users feel.
10. **Verify in a browser, on the built output.** The dev server hides bundle, hydration and caching problems. Run the production build, audit the rendered page at phone, tablet and desktop widths with `scripts/page_audit.py` (overflow, console, layout shift, labels, contrast, tap targets, focus), and look at the screenshots: in a measured run the audit found 28 defects on a page whose source looked ordinary. A clean audit is the floor, not the verdict. State what you could not check.
11. **Redirects after login stay on your site.** Validate `next` or `returnTo` as a same-origin relative path; an unchecked redirect is an open redirect.
12. **Check the installed versions.** React, Next, router and data-library APIs change across majors (caching defaults, async request APIs, form actions, compiler). Read `package.json` and that version's docs before writing framework code; do not rely on memory.

## working loop

1. **Read first**: `package.json`, the existing state and styling approach, a neighboring component, the conventions file. Match them; a second state library or a second styling system is a defect.
2. **Identify the data and its states**: where it comes from, who owns it, what loading, empty, error and long-content look like.
3. **Build the smallest vertical slice** (route, data, one component, all states), then widen.
4. **Verify**: type check, lint, tests, production build; then run the built app and run `python scripts/page_audit.py <url> --shots shots`: no horizontal overflow, no console errors, labels, contrast and focus pass, layout shift under 0.1. Tab through it yourself, check the states render, and look at the screenshots.
5. **Report**: what changed, commands run with results, bundle delta if measured, and what was not opened in a browser.

## decide

| situation | do |
| --- | --- |
| data comes from the server | server-side load or the query cache, never copy into a global store |
| state only one component uses | `useState` in that component |
| state shared across routes or shareable via link | URL state first, then a store |
| derived value | compute in render; memoize only if measured slow (and not if the compiler is in use) |
| long list | render plainly; virtualize when measured slow, and keep find-in-page and a11y in mind |
| above-the-fold image | explicit dimensions, high priority, preloaded; never lazy |
| new dependency | check its size and whether the platform already does it |
| design token or API contract missing | ask, or reuse what exists; do not invent one-offs |
| accessibility conflicts with the design | surface the conflict; never drop the label or the focus ring |
| non-idempotent write | no automatic retries; idempotency key or none |

## done means

- type check, lint, tests and production build pass; no hydration or console errors
- `scripts/page_audit.py` reports no issues at 390, 768 and 1024px on the built page, and the screenshots were reviewed
- keyboard path works (tab order, visible focus, escape closes overlays); labels on inputs
- all four states render; error text comes from codes, not raw messages
- no secret in the client bundle (search the build output)
- performance claims come from measurements on the build; the rest are labelled estimates
