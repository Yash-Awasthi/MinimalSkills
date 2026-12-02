# evals

Load when measuring quality, gating a change, comparing models or prompts.

## build the set

1. Start from reality: 20-50 cases from actual failures, support tickets, logs and hand-tested behaviors, including the ugly and adversarial ones. Early in a project each change has a large effect, so a small set is enough to start; grow it as you find failures.
2. Each case has an unambiguous expected outcome that two experts would agree on, ideally with a reference solution proving it is achievable. A 0% pass rate across good attempts usually means a broken case, not an incapable model.
3. Balance: cases where the behavior should happen and where it should not. A one-sided set trains one-sided systems.
4. Split dev and holdout (for example 70/30). Tune on dev only. Retire the holdout when you have looked at it too often.
5. Record the baseline before changing anything.

## grade outcomes, not paths

Check what the agent produced or changed (state in the environment, tests, the final answer), not the exact sequence of steps; valid agents find paths you did not anticipate. Check tool-use traces only where the path itself is the requirement (safety, permissions).

| output | grader |
| --- | --- |
| classification, extraction, structured | code: exact match, field-level precision and recall |
| code | tests pass, plus a human read of a sample |
| agent task with environment effect | inspect final state (files, rows, calls made) |
| free text | rubric per criterion with a model judge, calibrated to humans |
| safety | red-team set, binary per case |

Prefer code graders, then model graders, then humans for calibration. Model judges: pin the model and version, give a rubric with one criterion per judgment, allow an "unknown" answer, and compare a sample of at least 20 to human labels before trusting it. A judge that agrees with everything is broken.

## non-determinism

Run multiple trials per case. Report `pass@k` (at least one of k attempts succeeds: capability) separately from `pass^k` (all k succeed: reliability); a customer-facing agent lives or dies on the second. Isolate trials: shared state, caches or leftover files between runs create correlated results.

## statistics

An accuracy of 80% measured on 30 cases is 80% plus or minus about 14 points; on 100 cases plus or minus about 8. Differences smaller than the interval are noise.

- Compare variants on the same cases (paired). Use a paired bootstrap or McNemar test rather than two separate accuracies.
- Report the delta with its interval, not two bare percentages.
- Gate on the lower bound of the delta interval, not the point estimate. "Not below baseline minus 2 points" cannot be enforced with 100 cases: the noise is larger than the threshold.
- Samples needed per arm to detect a difference with 80% power at 5% significance, accuracy near 50%, unpaired:

| true difference | cases per arm |
| --- | --- |
| 20 points | ~100 |
| 10 points | ~400 |
| 5 points | ~1,600 |
| 2 points | ~10,000 |

Paired evaluation on the same cases needs fewer, depending on how often outcomes flip. With a small set, say which size of change you can and cannot detect; use it to catch big regressions, not to rank near-equal variants. Repeat trials reduce model noise but not case-sampling noise.

## gates

| metric | gate |
| --- | --- |
| task success | lower bound of the delta interval at or above the agreed tolerance |
| schema validity | 100% |
| safety / injection set | 0 failed; each partial names the control that blocked it |
| latency p95 and cost per task | within the product budget, measured |

Re-run the gate after any change to the prompt, tools, retrieval, harness or model version. Last month's pass says nothing about this week's model.

## practice

- Read transcripts, especially failures and surprising passes. Most eval bugs and most real defects show up there before any metric.
- Watch for saturation: when the set passes at about 100%, it no longer detects regressions. Add harder cases.
- Store the baseline with model id, prompt hash, tool versions, date and n. Cache runs by (prompt hash, input hash, model) so reruns are cheap.
- Pair offline evals with production monitoring: sampled traces, user feedback, and new failures promoted into the set.

## report

metric, n, interval, baseline, delta, what changed since the last run, and what the set does not cover.
