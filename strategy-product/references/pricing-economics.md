# pricing-economics

Load for pricing, packaging, unit economics and pricing experiments.

## pricing principles

- Price to the value delivered, bounded below by cost and above by the customer's alternatives. Cost-plus leaves value on the table and ignores willingness to pay.
- Choose the **value metric** carefully: what the customer pays for should scale with the value they get (seats, usage, outcomes, API calls) and be easy to understand and predict.
- Segment: self-serve, mid-market and enterprise differ in willingness to pay and needs. Packaging (good, better, best) lets customers sort themselves; make the middle tier the obvious target.
- Fences between tiers should be based on features or limits valuable to higher-willingness segments, not on arbitrary annoyances.
- Discounts are a decision, not a default: define who can give them and at what limits.
- Understand willingness to pay with several methods: competitor and substitute prices, customer value estimates (time saved x loaded cost), conjoint or van Westendorp or Gabor-Granger style surveys (stated preference, treat as directional), and real tests (new cohorts, A/B on price pages where ethical and legal).
- Price changes for existing customers need grandfathering or a notice period, a migration note and a reasoned expectation of churn.

## revenue and profit under price changes

Price elasticity of demand `e = %change in quantity / %change in price`. What a price change does depends on the demand model you assume, so say which: a first-order approximation (`q' = q(1 + e*dp)`) or constant elasticity (`q' = q(1 + dp)^e`). Computed for a +10% price change (`scripts` input in `evals/worked-example-src/econ_sim.py`):

| elasticity | revenue, first-order | revenue, constant elasticity | profit at 70% margin (first-order / constant) | profit at 20% margin (first-order / constant) |
| --- | --- | --- | --- | --- |
| -0.5 | +4.5% | +4.9% | +8.6% / +9.0% | +42.5% / +43.0% |
| -1.0 | -1.0% | **0.0%** | +2.9% / +3.9% | +35.0% / +36.4% |
| -2.0 | -12.0% | -9.1% | -8.6% / -5.5% | +20.0% / +24.0% |
| -3.0 | -23.0% | -17.4% | -20.0% / -14.1% | +5.0% / +12.7% |

Read it as follows. Revenue is exactly neutral at e = -1 under constant elasticity (the first-order shortcut shows -1% there, an artifact of the approximation), and falls for more elastic demand. **Profit is a different question**: with a 20% margin (variable cost is 80% of price) a price rise raises profit even when revenue falls, because each lost unit was low-margin (at e = -3, revenue -17.4% but profit +12.7%); with a 70% margin the same rise destroys profit once demand is elastic. So the break-even elasticity for a price rise depends on margin, and a price decision needs margin, not only revenue. Elasticity is not a constant: it differs by segment, tier and context and must be estimated from data or experiments. Label every modelled elasticity as an assumption and show profit and revenue over a range.

```
revenue_new = p*(1+dp) * q*(1+dp)**e          # constant elasticity; replace with your measured demand curve
profit_new  = (p*(1+dp) - c) * q*(1+dp)**e    # c = variable cost per unit
```

## unit economics

| metric | definition | note |
| --- | --- | --- |
| gross margin | (revenue - cost of serving) / revenue | include hosting, support, payment fees and, for AI products, inference cost |
| CAC | fully loaded acquisition spend / new customers | by channel; include sales time |
| payback period | CAC / (monthly gross margin per customer) | commonly judged in months; shorter is safer |
| LTV | gross margin per period x expected lifetime | sensitive to churn assumptions; use cohorts, cap lifetime |
| churn and retention | share of customers or revenue lost per period; cohort curves | separate logo churn from revenue churn; track net revenue retention |
| ARPA / ARPU | average revenue per account or user | segment it |

LTV is a function of the churn assumption, so show it across the plausible range: at $100 per month, 80% gross margin and $900 CAC, monthly churn of 2%, 3%, 5%, 8% and 12% gives an LTV of $4,000, $2,667, $1,600, $1,000 and $667 (LTV/CAC from 4.4 down to 0.7), while the payback period stays at 11.2 months throughout. Payback does not depend on churn; the lifetime value does, and churn is the number you know least about early. Use cohort retention curves, not blended averages, to see whether retention flattens. LTV to CAC ratios depend on definitions; compare like with like and treat any "rule of thumb" ratio as a starting point. Model revenue under different churn scenarios drawn from your observed range (for example pessimistic, expected, optimistic) before recommending a price or a growth plan.

## experiments on pricing and packaging

Test on new cohorts or specific segments, with a pre-registered primary metric (conversion, revenue per visitor, retention) and guardrails (support load, refunds, churn). Beware that price tests are sensitive to leakage (customers see each other's prices), novelty, and long feedback loops: revenue per visitor can look good while retention suffers 3 months later. Run long enough to see the lagging effects, and consider legal and fairness constraints on price discrimination.

## freemium, trials and usage-based pricing

- Free tiers are a marketing and learning cost; define the upgrade trigger and the cost to serve a free user.
- Trials need a time-to-value shorter than the trial; instrument activation.
- Usage-based pricing aligns cost and value but makes revenue and customer bills less predictable; offer caps, alerts and committed-use discounts, and model the variability.
- Seat-based pricing breaks when the product reduces the number of seats needed; reconsider the value metric if automation shrinks usage by humans.

## communicating price

Show the price, what is included, the limits and the renewal terms plainly. Avoid hidden fees and confusing meters. Provide a calculator for usage-based plans. Make cancellation as easy as signup.
