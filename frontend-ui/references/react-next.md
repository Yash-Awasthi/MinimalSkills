# react-next

Load for component structure, routing, rendering mode and hydration. Examples use React and the Next.js App Router; check the installed versions, since defaults (caching, request APIs, compiler, form actions) change between majors.

## structure

```
app/
  (marketing)/page.tsx
  dashboard/{layout,page,loading,error}.tsx
  api/health/route.ts
src/
  features/invoices/{components,hooks,api,schema.ts}
  components/ui/      # shared primitives
  lib/                # adapters, no JSX
```

Feature folders own their components, hooks, schemas and types. Cross-feature imports go through a public entry, not deep paths. One implementation of each primitive; a second Button is a review finding. Follow the repository's existing layout over this one.

## server and client components

| need | placement |
| --- | --- |
| data fetch, secrets, database | server component or route handler |
| state, effects, event handlers, browser APIs | client component |
| layout and static structure | server, with client leaves |
| context providers | client, mounted as low as possible |

- Default to server; add `"use client"` at the leaf that needs it. A client boundary pulls its whole imported subtree into the bundle and is a serialization boundary: pass plain serializable data, never functions or class instances (except server actions).
- Serialize only what the client renders; passing a full database row can leak fields.
- Server components cannot use hooks; client components cannot touch the database.
- Request-scoped dedupe with React `cache()`; know your framework version's fetch and route caching defaults before relying on them.

## effects, state and rendering

- Compute derived values during render. Reset state when an identity changes with a `key`, not an effect.
- Effects are for external synchronization with cleanup. Fetching in an effect needs cancellation and race handling; prefer a data layer.
- Keys are stable ids, never array indexes on reorderable lists.
- Memoization (`useMemo`, `useCallback`, `memo`) only for measured problems, and not at all if the React Compiler is enabled in the project. Wrong dependency arrays are the bug here; a lint rule catches them.
- Controlled inputs need `value` and `onChange`; do not mix controlled and uncontrolled.
- Use transitions and `Suspense` boundaries so slow parts stream instead of blocking the page; place boundaries where a loading placeholder makes sense.
- Error boundaries catch render errors only, not event handlers or async work.

## rendering modes

| mode | when | cost |
| --- | --- | --- |
| static | same for everyone, changes at deploy | build time |
| ISR / revalidate | content changes on a schedule | stale window |
| dynamic server render | per user or request | latency, no CDN cache |
| client-rendered | heavy interactivity after load, behind login | empty first paint, SEO limits |

Choose per route. Personalized responses must not be cached by shared caches (`Cache-Control: private, no-store`).

## hydration mismatches

| cause | fix |
| --- | --- |
| `Date.now()`, `Math.random()`, locale or timezone in render | compute on the client after mount or pass a stable value from the server |
| invalid HTML nesting (`div` in `p`, `a` in `a`) | fix the markup |
| reading `window` or `localStorage` during render | read in an effect or guard with a client-only boundary |
| browser extensions or injected scripts | `suppressHydrationWarning` only on the specific node, knowingly |
| ids generated differently on server and client | `useId` |

## forms and mutations

One path per form: a server action or a route handler, not both. Validate on the server (client validation is convenience). Return field errors keyed by name. Disable submit while pending, keep entered values on failure, and make the server function check authentication and authorization itself because it is a public endpoint. Use the framework's pending and optimistic primitives where available.

## accessibility floor

One `h1`, headings in order; every input has a programmatic label (placeholder is not one); visible focus; escape closes overlays and focus returns to the trigger; manage focus on route changes and dialog open (native `<dialog>` or an inert background); `aria-live` for async status; images have meaningful `alt` or empty `alt` when decorative; do not rely on color alone.

## other frameworks (principles transfer)

- **Vue**: `v-html` is an XSS sink; prefer `watch` with explicit sources over broad `watchEffect`; keep reactive state out of module scope on the server.
- **SvelteKit**: a store or module-level state written during SSR is shared across requests; use load data or per-request context.
- **Angular**: signals and `OnPush`; manage subscriptions (`takeUntilDestroyed`); provide a `track` expression in `@for` (or `trackBy` in older templates).
- **Astro / islands**: ship zero JS by default and hydrate only interactive islands.
- Whatever the framework: one state owner, schema at the boundary, four states, semantic HTML.

## review

```bash
pnpm lint && pnpm exec tsc --noEmit && pnpm build
```

Then run the built app and verify in a browser (design-tokens.md).
