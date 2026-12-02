# review

Load when reviewing a diff, PR or patch, yours or someone else's.

## order of attention

1. Does it do what was asked, including the cases the author did not think of?
2. Error paths: every failure branch has a defined outcome.
3. Concurrency and state: shared data, ordering, cancellation, idempotency.
4. Resources: closed, cancelled and released on every path.
5. Trust boundaries: input validation, authorization on the record, secrets, injection.
6. Tests: do they assert behavior, and would they fail if the code were wrong?
7. Naming, placement, style: last, and only if it costs nothing.

Review what is missing as hard as what is present: the guard that was deleted, the caller not updated, the test not written, the migration not included.

## reading the diff

```bash
git fetch origin
git diff --stat $(git merge-base origin/main HEAD)...HEAD
git diff $(git merge-base origin/main HEAD)...HEAD -- src/
```

Pin the range so the review is reproducible. Read deleted lines first; a removed guard is a behavior change. Read the tests next; they state what the author believes. Check callers of every changed signature (`rg "name\(" `). Run the tests and report failures verbatim. If a change is large, review by concern, not by file order.

## severity

| level | meaning | effect |
| --- | --- | --- |
| Critical | data loss, auth bypass, secret leak, crash on the main path | blocks |
| Required | wrong behavior, missing error path, uncovered risky branch | blocks |
| Optional | simpler shape, better name | author decides |
| Nit | style the linter allows | never blocks |

## finding shape

```
path/file.ts:42  [Required]
input:   POST /invoices with amount = -1
result:  row inserted with negative total; ledger no longer balances
fix:     reject amount <= 0 at the boundary and add the case to the test
```

No finding without a location and a trigger. "This looks wrong" is not a finding.

## red flags

- fallback, retry or longer timeout added instead of a cause
- `catch` that swallows or only logs
- retry on a non-idempotent call
- assertion weakened, test skipped, snapshot regenerated unread
- a new dependency for a few lines
- generated file edited by hand
- authorization by route but not by record (swap another user's id and diff the response)
- user input concatenated into SQL, HTML, shell or paths

## reviewing machine-written code

Look for what language models get wrong specifically: APIs, flags or config keys that do not exist in the installed version; plausible logic with an off-by-one or inverted condition; error handling that hides failure; invented helper names that shadow existing ones; duplicated utilities instead of reuse; confident comments that describe intent the code does not implement; tests that assert the implementation (mocks of the thing under test); expected values hard-coded or inputs special-cased to make a test pass; new dependencies. For every new dependency, check that it exists and is the intended project, not only that the name resolves: attackers register names that models repeatedly invent. Verify names against the repo and run the code.

## scope honesty

State what you did not read or run: vendored code, generated clients, migrations, lockfiles, large data. An unread file is unverified, not approved.

## output

Verdict (approve, approve with nits, request changes), findings in severity order, commands run with exit status, and what was not reviewed.

## sources

- "We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs" (USENIX Security 2025): 16 models, 576,000 samples, 19.7% of generated packages non-existent (205,474 unique names), higher for open-weight than commercial models; the models tested are now older, so treat the rate as a reason to check, not as a current constant.
- Anthropic system cards for Claude 3.7 Sonnet and Claude Opus 4 / Sonnet 4: special-casing and hard-coding to pass tests in agentic coding, and the reported decrease.
