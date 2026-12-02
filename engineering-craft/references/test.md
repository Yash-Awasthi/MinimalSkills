# test

Load when designing tests, triaging a flaky test, or deciding what to cover.

## principle

A test earns its place by failing when the code is wrong. Write it, watch it fail for the stated reason (read the failure text), write the smallest passing code, then refactor green. A test that has never been red proves nothing: break the code once and watch.

## what to test and at which layer

| layer | scope | use for |
| --- | --- | --- |
| unit | one function, no IO | branching, parsing, math, state machines |
| integration | module plus a real dependency | queries, handlers, queues, migrations |
| contract | consumer against provider | API shape between services |
| end to end | real stack, browser or device | a few critical journeys (money, auth, sign-up) |

Shape: many unit, fewer integration, a handful of e2e. Test behavior through the public interface; a test that breaks on a rename or refactor is testing structure. Mock the boundary you own (network, clock, filesystem), not the code under test; over-mocked tests pass while the system is broken.

Beyond examples: property-based tests for parsers, serializers and invariants (it finds the cases you did not imagine); mutation testing on critical modules to check that tests detect injected bugs; fuzzing for input parsers.

## naming and shape

Name the input and the outcome as a sentence: `rejects an invoice with a negative amount`. One logical assertion per test. Arrange-act-assert, no logic in tests.

```ts
it('rejects an invoice with a negative amount', async () => {
  const res = await post('/invoices', buildInvoice({ amount: -1 }));
  expect(res.status).toBe(400);
  expect(await res.json()).toMatchObject({ code: 'invalid_amount' });
});
```

## fixtures

One factory per domain object with overridable defaults. A fresh object per test, no shared mutable fixture. Inject time, randomness and ids; do not patch them globally. Snapshots only for stable, human-reviewed output, regenerated with the diff read.

## flaky tests

A flake rate above about 1% over 100 runs is a defect. Measure it, find the cause, quarantine with a filed issue. Never retry into green.

```bash
for i in $(seq 1 100); do <test command> || echo "fail $i"; done
```

| cause | signal | fix |
| --- | --- | --- |
| time | fails near midnight, DST, month end | inject a clock |
| order | fails alone, passes in the suite (or reverse) | remove shared state |
| async | fails under load | await the real condition, not a sleep |
| network | fails only in CI | stub the boundary, keep one real call elsewhere |
| collision | ports, temp paths, ids | allocate per test |

## coverage

Gate changed lines, not the global percentage. Cover parsers, money math and authorization decisions thoroughly. Skip theater on generated code, type declarations and glue. Coverage says what ran, not what was asserted.

## running tests honestly

A replayed result is not a run. Some tools cache test results: Go replays a cached pass for an unchanged package (`go test -count=1` forces a real run), and task runners and build systems (Turborepo, Nx, Gradle, Bazel) can restore a cached task output (use their force or no-cache flags when verifying). Most test runners (pytest, Jest) re-execute every time, so check how your project is wired before assuming. Run the failing test, then its neighbors, then the suite. Report the command and exit status.

## browser end to end

- Select by role and accessible name (`getByRole('button', {name: 'Approve'})`), not CSS classes.
- Wait on state, never on time: `await expect(rows).toHaveCount(3)`; no fixed sleeps.
- Authenticate once per worker via saved storage state; seed data through an API, not the UI.
- One browser context per test for isolation; keep trace, screenshot and video on failure.
- CI-only failures: check viewport, locale, timezone, fonts and parallelism first.

## load tests

Assert percentiles and error rate (p95 latency, failure rate), never the average. Ramp up before holding load so warmup is not measured as capacity. Change one variable per run.
