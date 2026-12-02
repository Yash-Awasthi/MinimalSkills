# worked example: a month-end bug (real run)

Load when you want to see the skill applied to a bug from report to verified fix. Everything below was executed in a sandbox (Python 3.12.3); outputs are real, trimmed only where marked `...`.

## the report

"March revenue is short. An invoice we raised on the evening of 31 March, New York time, shows up in April."

## 1. read before touching anything

Three files: `invoices.py` (`monthly_totals`, groups `(utc_timestamp, cents)` by month for America/New_York), `report.py` (its only caller), and `test_invoices.py` (one test, a mid-month invoice). The docstring promises the business's local month. The code does not appear to convert.

```
$ python3 test_invoices.py
.
Ran 1 test in 0.000s
OK
```

The suite is green and the bug is real: the one existing test cannot see it.

## 2. reproduce, then shrink

```
$ python3 -c "from invoices import monthly_totals as m; print(m([('2026-04-01T00:30:00+00:00', 5000)]))"
{'2026-04': 5000}
```

Expected `{'2026-03': 5000}` (20:30 on 31 March in New York). Probe the boundary with one invoice per run:

```
2026-03-15T12:00:00+00:00 {'2026-03': 1}     # mid month: fine
2026-04-01T03:59:00+00:00 {'2026-04': 1}     # 23:59 on 31 March local: wrong
2026-04-01T04:00:00+00:00 {'2026-04': 1}     # 00:00 on 1 April local: right
2026-03-01T04:30:00+00:00 {'2026-03': 1}     # 23:30 on 28 February local: wrong
```

## 3. hypothesis log

```
H1  month is taken from the UTC timestamp, never converted to local time
    prediction: only invoices within a few hours of a month boundary are wrong, in both directions
    result: confirmed (rows 2 and 4 above are wrong, rows 1 and 3 are right)
H2  off-by-one in a date range
    ruled out: there is no range logic; one string slice per row
```

No fallback, retry or special case is needed once the cause is known.

## 4. regression tests first (they must fail for the stated reason)

Four tests added: evening of month end, early-UTC morning of the first, local midnight, and a naive timestamp (the docstring says timestamps are UTC). Against the unfixed code:

```
FF..F
FAIL: test_early_utc_morning_of_the_first_belongs_to_previous_month
AssertionError: {'2026-03': 700} != {'2026-02': 700}
FAIL: test_evening_of_month_end_in_new_york_belongs_to_that_month
AssertionError: {'2026-04': 5000} != {'2026-03': 5000}
FAIL: test_naive_timestamps_are_treated_as_utc_not_machine_local
AssertionError: {'2026-04': 5000} != {'2026-03': 5000}
Ran 5 tests ... FAILED (failures=3)
```

Three red, for the right reason. Two passed before the fix: the mid-month test, and "local midnight starts the new month", which happens to be April under both the buggy and the fixed logic. That second test is a boundary guard, not evidence of the fix. Only the three red tests discriminate.

## 5. the smallest fix

```diff
-from datetime import datetime
+from datetime import datetime, timezone
+from zoneinfo import ZoneInfo
+
+BUSINESS_TZ = ZoneInfo("America/New_York")
...
         dt = datetime.fromisoformat(ts)
-        totals[dt.strftime("%Y-%m")] += cents
+        if dt.tzinfo is None:                      # documented contract: timestamps are UTC
+            dt = dt.replace(tzinfo=timezone.utc)
+        totals[dt.astimezone(BUSINESS_TZ).strftime("%Y-%m")] += cents
```

No renames, no reformatting, no other cleanup.

## 6. prove it

```
$ python3 test_invoices.py            ->  Ran 5 tests ... OK
$ python3 -c "...monthly_totals([('2026-04-01T00:30:00+00:00', 5000)])..."   ->  {'2026-03': 5000}
$ grep -rn monthly_totals --include=*.py .   ->  one caller, report.py, signature unchanged
$ python3 -c "from report import march_revenue; print(march_revenue([('2026-04-01T00:30:00+00:00', 5000), ('2026-03-15T12:00:00+00:00', 1000)]))"   ->  6000
```

The caller check matters: `report.py` was the only consumer, so no signature or behavior it depends on changed except the intended one.

## 7. why the naive-timestamp branch exists (a counterfactual, also run)

`datetime.astimezone()` on a naive datetime silently interprets it in the machine's local timezone. The fix without the `tzinfo is None` branch:

| machine TZ | tests with the branch removed | tests with the branch |
| --- | --- | --- |
| UTC | pass | pass |
| Asia/Kolkata | pass | pass |
| America/Los_Angeles | **fail** (naive test) | pass |
| Pacific/Honolulu | **fail** (naive test) | pass |

Without the branch the code works on two of the four machines, and the failing ones are the ones behind New York. A timezone test that passes on your machine proves little; the final fix is machine-independent. This is also the case for choosing the contract explicitly (naive means UTC, as the docstring says) instead of leaving it to the runtime.

## 8. not touched, reported instead

- Timestamps with a `Z` suffix parse with `fromisoformat` only on newer Python versions; not verified on the project's minimum version.
- The business timezone is hard-coded; a per-business setting would be a separate change.
- DST transitions are handled by `zoneinfo`; only the 8 March and 1 November 2026 shifts were reasoned about, not exhaustively tested.

## 9. the report

```
change:     monthly_totals now converts to America/New_York before grouping; naive timestamps are read as UTC
cause:      month was taken from the UTC timestamp (H1), so invoices near a month boundary landed in the wrong month
verified:   5/5 tests pass (3 failed before the fix for the stated reason); reproduction now returns {'2026-03': 5000};
            tests also pass under TZ=America/Los_Angeles and Pacific/Honolulu
callers:    one (report.py), unchanged
not verified: other Python versions; DST transition days beyond the cases above
noticed, untouched: hard-coded timezone; Z-suffix parsing on old Pythons
```

## the tempting wrong fixes

| shortcut | why it is wrong |
| --- | --- |
| change the expected value in the failing test | the requirement changed to match the bug |
| `if ts.endswith("T00:30:00+00:00")` or any special case on the sample input | passes the sample and not the class |
| subtract four hours everywhere | wrong for half the year (EST is UTC-5) |
| convert at the database layer | changes every other consumer of the data without checking them |
| add a retry or a try/except around the grouping | there is no failure to catch; the output is wrong, not erroring |
