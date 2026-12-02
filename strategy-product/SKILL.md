---
name: strategy-product
description: "Decide what to build and how to position, price and launch it: problem framing and diagnosis, evidence and research, opportunity sizing, prioritization, roadmaps, PRDs and one-pagers, OKRs and metrics, pricing and unit economics, competitive analysis, launch plans, stakeholder updates, and AI-product strategy (feature economics, evals as acceptance criteria, roadmapping under fast model change). Use when the task is a product or business decision or the document that records it. Not for implementation detail (engineering-craft) or prose polish (writing-docs)."
---

# strategy-product

Strategy is choosing: a diagnosis of what is really going on, a policy for dealing with it, and a coherent set of actions, including what you will not do. Most product documents fail by listing wishes, hiding the assumptions behind a number, or skipping the kill condition. This skill is about making the bet explicit, evidence-backed and falsifiable.

## route

- documents: one-pager, PRD, acceptance criteria, launch gates, stakeholder updates -> references/prd.md
- framing, evidence, positioning, competition, market sizing, roadmaps, OKRs, prioritization, decisions -> references/strategy.md
- pricing, packaging, unit economics, experiments -> references/pricing-economics.md
- AI features and products: when to build, economics, evals, risks, roadmapping under model change -> references/ai-products.md
- five measured simulations: price elasticity with margin, RICE stability, LTV versus churn, market-size ranges, flat-rate AI margins -> references/worked-example.md
- how to test this skill itself -> evals/README.md

## rules that matter

1. **Priority: evidence, then reversibility, then speed.** Move fast on reversible decisions with thin evidence; slow down for one-way doors.
2. **Start with the person and the job.** The first line names the user, the job they cannot do well, and what they do instead today. If the current workaround is not known, the problem is not understood.
3. **Separate evidence from assumption.** Every number carries a source, a period and a method; every estimate carries its range and the assumptions it depends on. A guess is labelled a guess. Never invent a market size, a quote, a metric or a customer.
4. **Behavior over opinion.** What people do (usage data, purchases, workarounds, support tickets) outweighs what they say they would do. Interviews find problems; they do not validate solutions or prices.
5. **A bet has a kill condition.** One primary metric, one guardrail, the threshold that proves it worked, and the observable, dated threshold that stops it. No threshold, no launch.
6. **A roadmap is a set of bets, not promises.** Each row has the problem, the metric, a confidence, a review date and an owner. Prefer outcomes and time horizons (now, next, later) over feature lists with dates.
7. **Write down what you are not doing.** The not-doing list ships with the roadmap; a cut nobody recorded is re-proposed next quarter.
8. **Scores order options; they do not decide.** Prioritization frameworks are for conversation and consistency. Record the reason for any override.
9. **Quantify with sensitivity, not false precision.** Show the number under pessimistic, expected and optimistic assumptions and say which assumption it is most sensitive to. Measured in simulations: multiplying the most likely value of each input gave $4.8M where the simulated median was $9.8M (P10 to P90 $4.0M to $21.8M); a RICE list's top and bottom were stable but its middle was noise; and LTV swung from $4,000 to $667 across plausible churn while payback did not move (references/worked-example.md).
10. **State the decision and the ask.** Every update and proposal puts the decision needed, the owner and the date in its first lines.
11. **Be honest about incentives and uncertainty.** Name the people who gain from each option, the risks you could not size, and what would change your mind.

## working loop

1. **Frame**: the decision to be made, who makes it, by when, and what is reversible about it.
2. **Diagnose**: gather evidence on the real problem (users, data, constraints, competitors); separate symptoms from causes.
3. **Generate options**, including "do nothing", "smallest test" and "buy or partner".
4. **Evaluate** against the primary metric, cost, risk and strategic fit with explicit assumptions and sensitivity.
5. **Recommend** one option with the reasoning, the kill condition and the first step; state what you did not research.
6. **Record**: the one-pager or decision record, the not-doing list and the review date.

## decide

| situation | do |
| --- | --- |
| no evidence | run the smallest test that could change the decision, before building |
| two metrics conflict | name the primary; the other becomes a guardrail |
| scope grows in review | cut a feature or move the date explicitly, never silently |
| a decision is reversible | decide faster with a lower evidence bar; set a review date |
| a decision is one-way (pricing migration, API shape, platform bet, shutting down) | slow down, run a pre-mortem, get the right approvals |
| a score contradicts judgment | investigate the inputs; override explicitly with a written reason |
| the plan depends on a model or vendor capability | roadmap for capability change (ai-products.md) |
| decision already made by the owner | state the main risk once, then execute and set the review |
| asked to invent a number, quote or customer | refuse; offer a range with assumptions or a way to measure |

## done means

- the problem statement names who, the job, and the current workaround
- evidence is listed with n, period and method; assumptions are labelled with ranges
- one primary metric, one guardrail, a target, a kill condition and a review date
- what is explicitly not being built, the risks and the owner are written
- the recommendation and the ask fit in the first lines
