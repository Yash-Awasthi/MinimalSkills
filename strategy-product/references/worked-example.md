# worked example: five numbers that look precise and are not

Load when you size a market, set a price, rank a roadmap, or defend a unit-economics claim. Each demonstration is a simulation in `evals/worked-example-src/econ_sim.py` (numpy, fixed seeds). **Every input is an explicit, illustrative assumption; none is market data.** What is measured is how much a conclusion moves when its assumptions move.

## 1. a price rise: revenue and profit under two demand models

+10% price, four elasticities, two ways of modelling demand, two margin structures:

```
      e | rev, linear  rev, const-e | profit at 70% margin (lin / const) | profit at 20% margin (lin / const)
   -0.5 |      +4.5%       +4.9% |   +8.6% /  +9.0%          |  +42.5% / +43.0%
   -1.0 |      -1.0%       +0.0% |   +2.9% /  +3.9%          |  +35.0% / +36.4%
   -2.0 |     -12.0%       -9.1% |   -8.6% /  -5.5%          |  +20.0% / +24.0%
   -3.0 |     -23.0%      -17.4% |  -20.0% / -14.1%          |   +5.0% / +12.7%
```

- At e = -1 the first-order shortcut says revenue falls 1%; the constant-elasticity model says it is exactly flat. **The demand model is a hidden assumption**: name it. (My own first version of this skill used the shortcut numbers without saying so.)
- With a 20% margin, a price rise at e = -3 lowers revenue by 17.4% and still raises profit by 12.7%. With a 70% margin the same rise at e = -2 lowers profit by 5.5%. A pricing decision needs margin and a measured elasticity, not revenue alone.

## 2. a RICE list under input uncertainty

Six features; reach and effort varied by a lognormal factor (sigma 0.3), impact by half a step, confidence by 0.15; 20,000 draws.

```
point order: Scheduled export (960), Dark mode (400), Bulk edit (213), Audit log (200), Mobile approvals (180), SSO (75)
Scheduled export  first in 81.3% of draws | rank 10th-90th percentile: 1-2
Dark mode         first in 16.5% of draws | rank 1-4
Bulk edit         first in  1.2% of draws | rank 2-5
Audit log         first in  0.5% of draws | rank 2-5
Mobile approvals  first in  0.4% of draws | rank 3-5
SSO               first in  0.0% of draws | rank 5-6
```

The top and the bottom are stable; the middle (ranks 2 to 5) is a four-way tie that a decimal in the score pretends to break. The score is for ordering and conversation. Decide the middle by strategy, dependencies and learning value, and write down the reason.

## 3. LTV depends on a number you know least

$100 per month, 80% gross margin, $900 CAC:

```
monthly churn   2%: life 50.0 months, LTV $4000, LTV/CAC 4.4, payback 11.2 months
monthly churn   3%: life 33.3 months, LTV $2667, LTV/CAC 3.0, payback 11.2 months
monthly churn   5%: life 20.0 months, LTV $1600, LTV/CAC 1.8, payback 11.2 months
monthly churn   8%: life 12.5 months, LTV $1000, LTV/CAC 1.1, payback 11.2 months
monthly churn  12%: life  8.3 months, LTV  $667, LTV/CAC 0.7, payback 11.2 months
```

A six-fold swing in LTV from plausible early churn guesses, with payback unchanged. A claim of "LTV/CAC above 3" is a claim about churn; show the table, and lean on payback when churn is unknown.

## 4. a market size from three inputs

Reachable accounts, three-year adoption and annual revenue per account, each a triangular range (low, mode, high); 100,000 draws.

```
point estimate (all modes): $4.8M | simulated P10 $4.0M, P50 $9.8M, P90 $21.8M  (P90/P10 = 5.5x)
share of the spread in log-revenue: reachable accounts 37%, adoption 46%, ARPA 17%
```

Two lessons. Multiplying the most likely value of each input gave $4.8M; the simulated median was $9.8M, because right-skewed inputs make the typical product larger than the product of the typical values. And the range is 5.5 times wide, with adoption the biggest contributor: research that first. A single market number with no range hides both.

## 5. flat-rate pricing for an AI feature

$20 per month, $0.02 per task, tasks per month lognormal (median 300, heavy tail), 100,000 users:

```
mean tasks 814; users costing more than they pay: 19.7%; the top 5% of users generate 41% of the cost; blended gross margin 18.6%
with a fair-use cap of 800 tasks: users hitting the cap 24.5%; blended gross margin 61.2%
with overage at $0.04/task above 800: blended gross margin 56.1%, users still unprofitable 0.0%
```

The median user is profitable and the plan still earns 18.6% because the tail drives the cost. A cap or an overage rate changes the margin by tens of points without touching the median user. Measure the real usage distribution; the mean is the wrong summary.

## the habits these produce

| situation | do |
| --- | --- |
| any modelled effect (price, adoption, churn) | name the model and show the result across a range |
| a prioritized list | read the top and the bottom as signal and the middle as a tie |
| a unit-economics ratio | state which assumption drives it (churn) and show it across that assumption |
| a market size | build bottom-up, show P10 to P90, say which input to research first |
| usage-priced or flat-priced AI | model the usage distribution, not the average |

## what this does not cover

Real demand curves, correlated inputs (churn and price are not independent), competitor reactions, cohort effects, and whether any of the assumed distributions describes your market. A simulation turns an assumption into an honest range; it does not make the assumption true.
