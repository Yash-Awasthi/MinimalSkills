# strategy

Load for problem framing, evidence, positioning, competition, market sizing, roadmaps, OKRs, prioritization and decision-making.

## diagnosis and framing

A good strategy starts with a diagnosis: what is the actual challenge, and why is it hard? Then a guiding policy (the approach chosen, including what is ruled out), and coherent actions that reinforce each other. A list of goals or buzzwords is not a strategy.

Frame the problem with the jobs-to-be-done lens: when [situation], the person wants to [progress], so they can [outcome]; what they currently hire to do it (including spreadsheets, workarounds and doing nothing); and the forces pushing them toward change or holding them back. Ask why repeatedly until you reach a cause you can act on, and check the cause against data, not belief.

## evidence ladder

From weakest to strongest: opinion and anecdote; stakeholder requests; customer interviews; support and sales logs; behavioral data (usage, funnels, retention); small experiments (fake door, concierge, prototype); real purchases and sustained usage. Move up the ladder in proportion to the cost of being wrong.

- Interviews: ask about past behavior and specific recent events, not hypotheticals ("tell me about the last time"). Do not pitch. Talk to enough people across segments to see patterns; recruit non-users and churned users too.
- Do not ask users what to build or what they would pay. Observe what they do and pay.
- Quantitative data tells you what and how much; qualitative tells you why. Use both.
- Beware survivorship (only active users), selection (only vocal users) and small-n generalization.

## opportunity sizing

Prefer bottom-up estimates (number of accounts you can reach x realistic adoption x revenue per account) to top-down "1% of a huge market". Show the formula, the sources and a range. Multiplying the most likely value of each input does not give the median: in a simulation with three triangular-distributed inputs, the product of the modes was $4.8M while the simulated median was $9.8M and the P10 to P90 range was $4.0M to $21.8M (5.5x), because the inputs are right-skewed. The input contributing most of the spread (adoption, 46%) is the one to research first. Distinguish total market, serviceable market and what you can obtain in a defined period. Cross-check with a second method. A market number you cannot rebuild from its parts is a decoration.

## positioning and competition

- Positioning answers: for whom, what category the customer puts you in, what unique value, why it is believable, and why now. Define it from the customer's alternatives (including the status quo), not from your feature list.
- Competitive analysis is from the customer's point of view: who do they consider, what jobs do competitors do better, where are they weak, what do they ignore, how do they price? A feature checklist grid rewards the broadest product, not the best fit.
- Decide where you will not compete. Durable advantage comes from things hard to copy: distribution, data, integration depth, switching costs, brand, cost structure, speed of learning.
- Watch substitutes and platform shifts, not only direct rivals.

## roadmaps

- Organize by problems and outcomes in horizons (now: committed and scoped; next: planned with discovery; later: directional bets), not by feature and date.
- Each row: problem, target metric, confidence, owner, review date, dependencies. Dates imply promises; use them only for externally committed items.
- Capacity is finite: show what is displaced when something is added. Reserve time for maintenance, reliability and learning.
- Publish the not-doing list alongside it. Review on a fixed cadence; kill or change bets when their kill conditions trigger.

## prioritization

Methods and when they help:

| method | use | caution |
| --- | --- | --- |
| RICE (reach x impact x confidence / effort) | ordering many comparable items | false precision; garbage inputs; effort in person-weeks, impact scale fixed in advance |
| ICE | quick triage | subjective; easy to game |
| impact versus effort grid | workshops, visual discussion | hides dependencies and risk |
| value versus risk, or WSJF | sequencing work with cost of delay | needs honest delay costs |
| Kano | features that delight versus must-haves | requires research |
| opportunity scoring (importance versus satisfaction) | finding underserved needs | survey-based |

The score orders the list; it does not decide. In a simulation (six items; reach and effort varied by a lognormal factor of sigma 0.3, impact by half a step, confidence by 0.15, 20,000 draws), the item with the highest point score stayed first in 81% of draws and the lowest-scoring item stayed in the bottom two, but the middle of the list was noise: one item's rank ranged over 1 to 4 and three others over 2 to 5. Trust the top and the bottom of a RICE list and treat the middle as a tie to be broken by judgment, strategy and dependencies. Check the top and bottom for sense, sensitivity-test the inputs, and write the reason for every override (an enterprise deal can justify a low-RICE item; say so and cap the exception). Strategic fit, dependency, risk and learning value are not in the formula. Prefer fewer, larger, clearer bets to a long ranked backlog.

## OKRs and metrics

- Objective: qualitative and inspiring, one sentence, no numbers.
- Key results: outcomes with a baseline, a target and a date ("p95 latency from 900ms to 300ms by 30 June"); a KR phrased as a task ("ship the export") is a project, not a result. Few (about three) per objective.
- Add guardrail metrics for what must not get worse (quality, reliability, support load, margin).
- Instrument before launch; define the metric precisely (numerator, denominator, window, exclusions) and where it is computed. Leading indicators predict; lagging indicators confirm.
- Beware Goodhart's law: a measure that becomes a target gets gamed. Use pairs of metrics and read qualitative signals.
- Inputs (what we do) and outputs (what ships) are not outcomes (what changes for users and the business).

## decision-making

- Classify decisions by reversibility and stakes. Delegate and speed up reversible ones; escalate and slow down one-way doors.
- Pre-mortem: imagine it failed in a year; list the likely reasons; address the top ones now.
- Write down the options, the criteria and the weights before you look at scores, to avoid rationalizing a favorite.
- Decide who decides (one accountable owner), who must be consulted, and by when. A decision with no owner is relitigated.
- Disagree and commit works only if the disagreement was heard and the review date exists.
- Look for the disconfirming evidence on purpose. Ask what would have to be true for the opposite choice to be right.

## working with data and research honestly

Report n, period and method. Use ranges for estimates. Do not round up metrics or cherry-pick windows. Separate correlation from causation and use experiments (data-ml/references/analysis.md) where a causal claim matters. Quote customers verbatim with source and date; never fabricate quotes or testimonials.

## sources and evidence

- RICE as defined by Intercom (reach x impact x confidence / effort) and Rumelt's diagnosis, guiding policy and coherent action are the standard references; the simulation figures above come from `evals/worked-example-src/econ_sim.py`, with every input an explicit assumption.
