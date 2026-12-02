# worked example: four silent failures, measured

Load when you want evidence for why the rules in SKILL.md exist, or a template for checking your own pipeline. Everything below was run in a sandbox (numpy 2.5.4, pandas 3.0.6, scikit-learn 1.9.1, fixed seeds); the numbers are real, and the script is in `evals/worked-example-src/leakage_demos.py`. None of these failures raises an error. Each produces a plausible number.

## 1. feature selection before cross-validation

Data: 100 rows, 5,000 columns of pure noise, labels drawn independently of every column. The true achievable accuracy is 0.50 by construction. Twenty seeds each.

```
selected on all data, then CV : mean 0.88  sd 0.02  (min 0.82, max 0.92)
selection inside the pipeline : mean 0.50  sd 0.05  (min 0.43, max 0.59)
```

The wrong version picked the 20 columns most correlated with the labels using every row, then cross-validated. By chance some noise columns correlate with any labeling of 100 rows, and the held-out folds had already voted on which columns to keep. The fix is structural: put the selector in a `Pipeline` so it is refit on each training fold. No hyperparameter or model change can substitute for that.

Rule it supports: fit every data-dependent step (selection, scaling, imputation, encoding, target encoding, resampling) on the training fold only.

## 2. correlated rows split at random

Data: 200 users, 20 rows each. Each user has a fingerprint in the features; the label is random per user, so there is no real signal to learn. A random forest.

```
random row split  : accuracy 0.97   <- the model memorized users
split by user     : accuracy 0.51   <- what new users would get
```

The same model, the same data: 0.97 versus 0.51. Rows from one user appear on both sides of a random split, so the model recognizes users instead of learning anything. Use `GroupKFold` (or a group-aware split) when rows share an entity, and a time split when the future must not inform the past. Ask of any split: what is the unit I will see in production that I have never seen in training?

## 3. a join that silently multiplies rows

```
orders 3 rows, merged 5 rows, revenue before 2100, after 3300
validate='many_to_one' raises: Merge keys are not unique in right dataset; not a many-to-one merge
```

One customer had two address rows. The merge duplicated that customer's orders and inflated revenue by 57%, with no warning. The defenses are cheap: state the expected cardinality in the code (`validate=`), assert the row count after the join, and check the sum of the measure before and after.

## 4. a metric without n, an interval or a baseline

"80% accuracy" on 100 test rows where 70% of rows are the majority class:

```
model 80/100: 95% interval [0.71, 0.87]
majority-class baseline: 70/100 = 0.70, interval [0.60, 0.78]  -> the intervals overlap
```

A model that always predicts the majority class scores 0.70 here. The 10-point lead is inside the noise at n = 100. Report the evaluation set, n, an interval, and the baseline beside every metric; for imbalanced targets choose precision, recall or PR-AUC by the cost of errors, not accuracy.

## a bonus: pandas 3 changes behavior without raising

Tested on pandas 3.0.6: the default text dtype is `str`, derived objects never write through to their parent (copy-on-write), and a chained assignment (`df[df.a > 1]["b"] = 0`) leaves `df.b` at `[10, 20, 30]` with only a `ChainedAssignmentError` warning, while `df.loc[df.a > 1, "b"] = 0` gives `[10, 0, 0]`. Code that worked on an older pandas can now do nothing, silently. Read the installed version, and turn that warning into an error in tests.

## the checklist these four produce

| before trusting a number | check |
| --- | --- |
| any data-dependent step | is it inside the pipeline, refit per training fold? |
| the split | by the production unit (entity or time), not by row? |
| every join | cardinality declared, row count and measure totals checked? |
| every metric | evaluation set, n, interval, baseline, and a metric that matches the cost of errors? |
| every library upgrade | did the semantics change without an error? |

## what this does not cover

Synthetic data isolates each mechanism; real leakage is subtler (a feature recorded after the label, a duplicated row across splits, a target-derived column). The demonstrations show size and direction, not what you will see on your data. The only reliable defense is to audit your own split and features with the questions above, then confirm a suspiciously good result by breaking it on purpose (shuffle the labels and check that the score falls to chance).
