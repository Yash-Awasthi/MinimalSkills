---
name: data-ml
description: "Work with data and models: loading, cleaning, joining and validating datasets; pipelines and dbt; exploratory and statistical analysis; experiments and A/B tests; tabular ML, evaluation and leakage; Hugging Face models and datasets, fine-tuning, embeddings and retrieval evaluation; computer-vision preprocessing; notebooks and plots. Use for any task that transforms data, analyzes it, trains or evaluates a model, or builds a data pipeline. Not for agent or LLM-application design (ai-agents-orchestration) or server persistence layers (backend-api)."
---

# data-ml

Data and ML work fails quietly: a join that multiplies rows, a feature from the future, a normalization that runs fine and wrecks accuracy, a metric with no interval. Nothing throws an error. The discipline is to inspect before you transform, state what each row is, and refuse to trust a number you cannot reproduce or bound.

## route

- ingestion, cleaning, joins, dbt, backfills, quality checks, notebooks -> references/pipelines.md
- exploratory analysis, statistics, experiments and A/B tests, tabular ML, metrics, time series -> references/analysis.md
- Hugging Face assets, fine-tuning, embeddings, retrieval evaluation, computer vision -> references/models.md
- four measured demonstrations of silent failures (selection leakage, row-split leakage, join fan-out, metric without baseline) -> references/worked-example.md
- how to test this skill itself -> evals/README.md

## rules that matter

1. **Priority: no leakage, then reproducibility, then speed.** A leaked metric is a wrong metric.
2. **Inspect before you transform.** Shape, dtypes, null rate per column, cardinality, duplicates on the key, value ranges, date coverage, and a look at real rows. `df.info()` is not inspection.
3. **State the grain.** One row per what? Write the key and assert it is unique. A join that changes row count is a defect until explained; never dedupe silently to make a join "work".
4. **Split by the unit that generalizes.** By entity (user, patient, document group) or by time, never by row when rows are correlated. Fit scalers, imputers, encoders and feature selectors on train only (use a pipeline). A feature that needs a value from after the prediction time is leakage: drop it. The cost is large and silent: in a measured run, selecting features on all the data before cross-validation scored 0.88 on pure noise whose true accuracy is 0.50, and a random row split scored 0.97 where a split by user scored 0.51 (references/worked-example.md).
5. **Beat a dumb baseline first.** Majority class, last value, a regularized linear model, a gradient-boosted tree on tabular data. A complex model that does not clearly beat the baseline is not a result. Choose the metric that matches the cost of errors before training.
6. **Every metric carries its evaluation set, n, interval and date.** Small samples and small differences are noise until shown otherwise. One seed is an anecdote.
7. **Raw data is immutable.** Land it with a pull date and checksum; transform downstream in code. Re-running from raw must reproduce the output. Record data version, code version, config and seed with every result.
8. **Fail loudly at the boundary.** Validate schema and ranges at ingest and fail the run rather than coerce. Alert on absence too: a job that stopped looks like a job that succeeded.
9. **Treat downloaded models and data as untrusted code and content.** Pin to an immutable revision, prefer safe weight formats (safetensors) over pickle, do not enable remote code execution by default, read the license and card, and never put tokens in notebooks or repos.
10. **Privacy and rights are part of the data.** Personal data in a dataset stops the work until it is masked, minimized or justified. Unclear license means ask before use.
11. **Claims match the design.** Correlation is not a cause; a model trained on one population does not describe another; a holdout looked at repeatedly stops being a holdout.

## working loop

1. **Question and success measure**: what decision will this inform, and what number would change it?
2. **Inspect** the data (above), read the schema docs and talk to the definition of each field.
3. **Baseline** with the simplest thing that could work; record its score.
4. **Iterate one change at a time** against a validation set; keep a run log.
5. **Check for leakage** whenever a result looks too good: audit the split, the features and duplicates across splits.
6. **Final evaluation once** on the held-out set; report metric, n, interval, and where the model fails (by segment).
7. **Reproduce from raw** before declaring done.

## decide

| situation | do |
| --- | --- |
| a key column has a high null rate | stop; inspect the source and the join before imputing |
| duplicate ids after a join | fix the join key or grain; do not dedupe silently |
| metric jumps on the test split | audit for leakage (duplicates, time, group, preprocessing) |
| under ~1,000 rows | report n and intervals beside every metric; prefer simple models and cross-validation |
| imbalanced target | choose precision, recall, PR-AUC or cost-based metrics; accuracy hides the rare class |
| feature needs future information | drop it |
| data larger than memory | stream or use an engine built for it (DuckDB, Polars lazy, warehouse SQL, Spark) |
| embedding model changes | reindex the whole corpus |
| notebook is getting long or shared | extract a module with a test |
| need a causal claim | design an experiment or state the assumptions plainly |
| personal data present | stop; mask, drop or get approval |

## done means

- inputs listed with versions and row counts; outputs with row counts and schema
- row counts checked before and after each join and filter
- tests or assertions green (dbt tests, schema checks, uniqueness)
- split described (by what, sizes, no overlap); preprocessing fit on train only
- every metric with n, interval, eval set and date; baseline reported beside it
- rerun from raw reproduces the output; what is sampled, estimated or unverified is stated
