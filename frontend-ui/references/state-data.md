# state-data

Load for fetching, caching, mutations, forms and error handling.

## who owns what

| state | owner | tool |
| --- | --- | --- |
| server data | the server-state layer | framework loaders and server components, or a query cache (TanStack Query, SWR) |
| shareable view state (filters, tabs, page) | the URL | search params |
| form draft | the form | native form state or a form library |
| cross-component UI state | a small store or context | Zustand, signals, context |
| derived values | computed in render | selectors; memoize only when measured |

Copying server data into a store creates two truths that drift. Pick one owner.

## queries

```ts
useQuery({ queryKey: ["invoice", id], queryFn: ({ signal }) => api.invoice(id, { signal }), staleTime: 30_000 });
```

- The query key is cache identity: include every input that changes the result.
- `staleTime` is how long data counts as fresh; `gcTime` is how long unused data is kept. Do not refetch stable data on every mount.
- Pass the abort signal to `fetch` so unmounted or superseded requests cancel.
- Avoid request waterfalls: parallelize independent requests, prefetch on intent (hover, route link), and fetch on the server where possible.
- Dependent queries are enabled only when their inputs exist.

## mutations

```ts
useMutation({
  mutationFn: api.updateInvoice,
  onMutate: async (next) => {
    await qc.cancelQueries({ queryKey: ["invoice", next.id] });
    const prev = qc.getQueryData(["invoice", next.id]);
    qc.setQueryData(["invoice", next.id], next);
    return { prev };
  },
  onError: (_e, next, ctx) => qc.setQueryData(["invoice", next.id], ctx?.prev),
  onSettled: () => qc.invalidateQueries({ queryKey: ["invoice"] }),
});
```

- Optimistic updates only when the UI can roll back cleanly and the server will almost always accept. Server-owned fields (ids, timestamps, computed totals) wait for the response.
- Invalidate every view of the data: detail, list and counts.
- Non-idempotent writes are never auto-retried; send an idempotency key if a retry is possible.
- Prevent double submit with a pending state, not a timer.

## errors

- One error shape from the API (`{ code, message, fieldErrors? }`); the UI maps `code` to user text and localizes it. Never render a server message raw.
- Retry only transient failures (network errors, 408, 429, 5xx) with backoff and a total deadline; never retry 4xx.
- Distinguish: field errors (shown at the field), recoverable errors (retry button, input preserved), and fatal errors (error boundary with a way back).
- 401 sends to sign-in with a return path; validate the return path as a same-origin relative URL. 403 shows a permission message, never a redirect loop.
- Log with a code and request id; do not log secrets or form contents.

## contracts

Define the schema once and infer types from it (Zod, Valibot, or the framework's equivalent); parse responses and inputs at the boundary. When client and server share a TypeScript codebase, typed procedures (tRPC or framework server functions) remove a hand-written client; use one transport per resource. Check the schema library's version for API differences between majors.

## forms

```ts
const Schema = z.object({ amount: z.coerce.number().int().positive() });
const parsed = Schema.safeParse(Object.fromEntries(formData));
if (!parsed.success) return { fieldErrors: parsed.error.flatten().fieldErrors };
```

- Form values are strings until parsed; coerce deliberately.
- Same schema on client and server; the server result is authoritative.
- Validate on submit, then re-validate on change after the first failed submit; not on every keystroke.
- Show each error beside its field with `aria-describedby`/`aria-invalid`, move focus to the first invalid field, keep entered values after an error (a long form that clears on failure loses the user).
- Use appropriate `type`, `inputmode` and `autocomplete` attributes; they are free usability and accessibility.

## offline and persistence

`localStorage` and cookies are readable by any script on the page, so never store session tokens in them; use HttpOnly cookies set by the server. Treat anything read from storage as untrusted input and parse it. Version stored data so old shapes do not crash new code.

## review

No fetch inside a render body (client side); no effect that mirrors props into state; no index keys on reorderable lists; every mutation has success, error and pending handling; every async view has loading, empty, error and success.
