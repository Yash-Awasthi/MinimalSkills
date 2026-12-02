# analysis

Load for exploratory and statistical analysis, experiments and A/B tests, tabular ML, metrics and time series.

## exploratory analysis

Start with the question, then look: distributions (not just means), outliers, missingness patterns (is it random?), time coverage and gaps, category cardinality, duplicates, relationships between fields, and the definition of each column from its owner. Slice by segment; aggregates hide subgroups (Simpson's paradox). Plot before modeling. Keep a note of every filter and exclusion you apply and why; they are part of the result.

## statistical claims

- Quantify uncertainty: confidence or credible intervals, bootstrap for odd statistics. A point estimate without n and an interval is an opinion.
- Many comparisons produce false positives. Decide the metrics before looking, correct for multiple tests (or label exploratory findings as such), and do not stop an experiment when the p-value looks good.
- Effect size matters beyond significance: a tiny, significant effect may be irrelevant; a large, non-significant one on a small sample is inconclusive.
- Correlation is not cause. Confounders, selection effects and survivorship bias are the usual culprits. For a causal claim: randomize, or state the identifying assumptions and test them.
- Check assumptions (independence, distribution, outliers) or use methods that do not need them. Repeated measures on the same user are not independent samples.

## experiments and A/B tests

1. Write the hypothesis, primary metric, guardrail metrics (latency, errors, revenue per user), unit of randomization and the minimum effect worth detecting.
2. Compute the needed sample size from baseline rate, variance and that effect, at your power and significance targets; run for whole business cycles (full weeks) at least.
3. Randomize at the unit that experiences the treatment (user, not session, when behavior persists); keep assignment stable.
4. Check for sample ratio mismatch (assignment counts differ from the planned split) before reading results; it signals a bug and invalidates the test.
5. Analyze as planned. Sequential peeking needs sequential methods; otherwise fix the horizon.
6. Report effect, interval, guardrails and segments (as hypotheses), then decide with the cost of being wrong in mind.

## tabular ML

- Baselines first: dummy predictor, a regularized linear or logistic model, then gradient-boosted trees, which are the strong default on tabular data. Reach for deep models when the data type (text, images, sequences) or scale calls for it, and prove they beat the tree baseline.
- Put preprocessing inside a pipeline fitted on training folds only (imputation, scaling, encoding, feature selection), so cross-validation does not leak.
- Cross-validation matches the deployment split: group k-fold when entities repeat, forward-chaining for time. Tune hyperparameters on validation folds; touch the test set once.
- Categorical features: handle unseen categories; beware high-cardinality identifiers that memorize (and leak). Target encoding must be done inside folds.
- Class imbalance: prefer proper metrics, class weights or threshold tuning over naive resampling; if you resample, do it inside the training fold only.
- Calibration: if probabilities drive decisions, check calibration curves and recalibrate. A good AUC says nothing about whether 0.8 means 80%.
- Explainability: use permutation importance or SHAP as diagnostics; do not narrate importances as causal.
- Slice evaluation: performance by segment, and against a fairness or business criterion where relevant.

## metrics

| problem | use | beware |
| --- | --- | --- |
| classification, balanced | accuracy, F1 | accuracy when classes are skewed |
| classification, rare positives | precision, recall, PR-AUC, cost-weighted loss | ROC-AUC looks good when negatives dominate |
| regression | MAE, RMSE, MAPE with care | MAPE explodes near zero; choose by cost of error |
| ranking and retrieval | recall@k, MRR, nDCG | evaluating on the training corpus |
| forecasting | MAE or scaled error against a naive forecast | no baseline comparison |
| generation or judgment | rubric with calibrated judges (ai-agents-orchestration evals) | judge bias, small n |

Tie the metric to the decision: choose the threshold from the costs of false positives and false negatives, not from 0.5.

## time series and forecasting

No random splits: train on the past, validate on the future (walk-forward backtests across several origins). Features may use only information available at the prediction time, including lags computed correctly and revised-data issues (the value as first published, not as later corrected). Compare to seasonal naive and simple smoothing baselines before anything exotic. Report error by horizon. Watch for regime changes and holidays.

## reproducibility

Fix and record random seeds; log data version (hash or snapshot id), code commit, library versions, hyperparameters and metrics for every run (a tracker or a simple run table). Report variation across seeds for anything stochastic. Save the exact split, not just the seed that generated it. Keep a README that lets a stranger rerun from raw.

## deployment realities

Training and serving must compute features identically (train-serve skew); monitor input drift, prediction distribution, and delayed ground-truth metrics; define retraining triggers and rollback. A model with no monitoring decays unseen.
