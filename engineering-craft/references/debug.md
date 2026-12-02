# debug

Load when a symptom exists and the cause does not.

## loop

1. Reproduce with one command; record it and its exit status. If you cannot reproduce, do not guess a fix; gather evidence (below).
2. Read the error literally and completely, including the first frame in your code and the last "caused by". Most bugs are described in the message you skimmed.
3. State a hypothesis as a prediction: "if X, then changing Y changes Z". Test one variable. Keep a one-line log:

```
H1  cache key omits tenant -> B sees A's row          not it: key includes tenant
H2  worker reuses pooled connection after rollback    confirmed: pool returns a dirty connection
```

4. Fix the trigger, not the symptom. Write the regression test first and watch it fail for the right reason.
5. Re-run the reproduction, then the suite.

Three failed hypotheses means your model of the system is wrong. Stop poking; re-read the path from the entry point and check the assumption you were surest about.

## reproduce

- Shrink the input before reading code; the bug is often in what you delete.
- Pin the environment: timezone, locale, env vars, feature flags, seed, versions (runtime, lockfile hash, database, browser).
- Reproduces only on one machine: diff the environment before diffing code (`printenv | sort`, `pip freeze`, `node -p process.versions`, `uname -a`).
- One in ten runs: a race or state leak. Run 20 to 100 times and count.

## narrow

```bash
git bisect start HEAD <good>
git bisect run <predicate>      # exit 0 good, non-zero bad, nothing else; 125 to skip
git log -S"symbol" --oneline    # commits that changed the count of a string
git log -L 40,80:path/file      # history of a function body
```

Automate the predicate; a flaky predicate bisects noise. For clean history, bisect the input by halves and keep each shrunk case as a fixture.

## by symptom

| symptom | first checks |
| --- | --- |
| works locally, fails in CI | env vars, versions, timezone, case-sensitive paths, missing build step |
| intermittent | shared mutable state, ordering, missing await, timers |
| slow after a change | N+1 queries, unbounded loop, sync IO on the hot path, lost index |
| memory grows | listeners not removed, caches without eviction, closures holding references |
| hangs | lock order, unbounded wait, missing cancellation or timeout |
| wrong only sometimes | race, stale cache, float rounding, timezone, locale |
| fails only under load | pool size, file descriptors, thread starvation, rate limits |
| fails after deploy only | config drift, migration not run, stale build artifact |
| fails for one user | data shape, locale, permission, tenant routing |

## races

1. Assume the interleaving is legal until proven otherwise; "it can't happen" is the bug report.
2. Widen the window (a sleep between the two operations) and confirm the failure rate rises.
3. Log with a monotonic clock and a request id, sort by time.
4. Name the broken invariant ("one row per (user, day)", "balance never negative").
5. Enforce it with the narrowest primitive: unique index, conditional update, single writer, or a lock held across both steps. Remove the artificial sleep and run 100 times.

## memory and crashes

```bash
node --heapsnapshot-signal=SIGUSR2 app.js          # snapshot on demand
valgrind --leak-check=full ./bin                    # native leaks
gdb -p <pid> -ex "thread apply all bt" -ex detach   # all stacks, leave process alive
kubectl logs deploy/api --previous                  # the container that died
```

A crash loop is explained by the previous container's log. An OOM kill leaves no stack: check the kernel log or cgroup events. A flat JS heap with growing RSS is native memory.

## production, no repro

1. Mitigate first (flag off, rollback, shed load); diagnose after.
2. Line up deploy time, error onset and latency onset. A deploy inside the window is the first suspect.
3. Follow one failing request id across logs, traces and metrics; one request end to end beats a thousand aggregates.
4. Check dependency edges (DB connections, queue depth, third-party status) before the code.
5. Fix forward only with a tested revert path.

## tools

Print at the boundary where data enters, not where it fails. Prefer a debugger for large state and one print when the path is obvious. `pytest -x --lf`, `strace -f -e trace=network`, `node --inspect-brk` are the usual first tools. Delete debug output before committing.

## stop and ask

No reproduction after two honest attempts: ask for input, version and environment. Do not "fix" what you cannot observe.
