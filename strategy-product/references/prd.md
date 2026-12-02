# prd

Load for one-pagers, PRDs, acceptance criteria, launch plans and stakeholder updates.

## one-pager

```
problem:    who cannot do what, what it costs them today, what they do instead
evidence:   n interviews, n tickets, one behavioral metric with period
bet:        the smallest change that could move it
metric:     one primary (target, baseline), one guardrail
kill if:    observable, dated condition that stops the bet
not doing:  explicitly out of scope
risks:      what could make it fail, and the mitigation
owner / review date
```

Keep it to one page. If it grows, the problem statement is carrying solution detail that belongs in the spec.

Example: "finance admins cannot reconcile 400 invoices a month because the export is CSV only. Evidence: 34 tickets in 90 days, 6 interviews, 2.1% of sessions reach the export page. Bet: scheduled export, aimed at cutting reconciliation time from 6h to 2h per month. Kill if fewer than 10% of admins enable it within 30 days."

## PRD

| section | content | typical failure |
| --- | --- | --- |
| context | the problem, the evidence, why now | a solution without a problem |
| users | who, how many, which segment, their situation | "everyone" |
| goals and non-goals | what success is, what is out | no explicit out |
| scope | in, out, later | scope that expands silently |
| behavior | flows, states, edge cases, errors, permissions, empty and failure states | happy path only |
| metrics | primary, guardrail, instrumentation, how it will be read | no event defined, no baseline |
| risks and open questions | what could fail, what is unknown, who will answer | optimism |
| rollout | flag, cohort, staging, rollback, comms | big bang |
| dependencies | teams, vendors, legal, data | discovered late |

Write acceptance criteria as testable statements: "A user with two invoices sees both within 2 seconds on a mid-range device", "export of 50,000 rows completes or reports a specific error". Ask of each requirement: could QA fail it? Prefer describing the problem and constraints over prescribing the UI, so design and engineering can find better solutions. Include accessibility, privacy, security, localization and performance expectations where relevant. For AI features add eval criteria (ai-products.md).

## launch plan

| gate | evidence | owner |
| --- | --- | --- |
| rollout control | feature flag with percentage rollout, tested off-switch | engineering |
| quality | tests, evals (for AI), bug bar defined, load tested if relevant | engineering |
| docs and support | help content, changelog, support macros, escalation path | docs, support |
| billing and legal | price in the system, proration tested, terms, privacy review | finance, legal |
| analytics | events fire in staging; dashboard shows adoption, errors and the guardrail | product |
| comms | one owner, one date, one message, internal enablement | marketing, product |
| rollback | who can flip it and how fast; data migration reversibility | engineering |

Roll out in stages (internal, small cohort, wider, everyone) with explicit hold criteria between stages. Decide beforehand which numbers pause the rollout. Missing gates mean a beta, and it is labelled one.

## launch tiers

Not every launch needs a campaign. Tier by customer impact and revenue risk: quiet release with changelog, announced feature with docs and email, major launch with coordinated marketing and sales enablement. Match comms effort to the tier.

## stakeholder update

```
decision needed:  approve rollout to 25% on <date>
why now:          adoption 40% at 5%, error rate flat at 0.2% (n, period)
cost:             2 engineer-weeks, no new infrastructure
risks:            legacy CSV encoding; mitigation in the doc
ask:              yes or no by <date>
```

One decision per update, in the first line. Every number has its period and base ("up 4 points in 6 weeks across 120 accounts"). The risk line names the mitigation, not just the worry. Status updates use state (on track, at risk, blocked) with the reason and the date it changes. An update with three asks gets none.

## decision records

When a choice is hard to reverse, record it: decision, context, options considered and why not, expected consequences, owner, date, review trigger. Link it from the roadmap row.
