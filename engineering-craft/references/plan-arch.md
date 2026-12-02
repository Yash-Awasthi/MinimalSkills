# plan-arch

Load when starting a feature, refactor, migration, or a decision that outlives the task.

## slice first

1. Restate the goal in one sentence and name how you will know it works.
2. List constraints: runtime, compatibility, deadline, team conventions, what must not change.
3. Cut the smallest vertical slice that proves the path end to end and is shippable alone. Horizontal layers with no caller are not progress.
4. Write the contract before the code: types, signatures, error cases. A name is a decision.
5. Name the files to touch, in order, and the check that proves each step. Execute in that order and report deviations.

Before coding, find what already exists:

```bash
rg "name|concept" --stats      # is this already here
git log --oneline -20 -- path/ # recent churn in the area
```

Read the dependency manifest and the conventions file. Reuse the repo's pattern; do not introduce a second one.

## reversibility sets the effort

| decision | reversibility | default |
| --- | --- | --- |
| library choice | high | the boring, installed one |
| data model, public API, wire format | low | write the migration and compatibility plan first |
| sync call vs queue | medium | start sync, measure |
| splitting a service or repo | low | not without a second team and a measured reason |

Spend deliberation on the irreversible decisions; decide quickly on the rest.

## migrations

Expand, then contract: add the new shape (nullable, backward compatible), backfill in batches, deploy readers and writers that handle both, switch over, then drop the old shape in a later release. Every step is independently deployable and revertible. Strangler pattern for legacy replacement: route a slice through the new path, compare outputs, then delete the old branch.

## record the decision

Write a short ADR (`docs/adr/NNNN-title.md`) when a decision is hard to reverse or changes a public interface:

```
status: accepted | superseded by NNNN
context: the forces, three lines
decision: what, one line
consequences: what gets easier, what gets harder, what is now impossible
```

Superseded ADRs stay, marked. Deleting history makes the same argument recur.

## boundaries and modules

- Deep modules: small interface, substantial behavior. A pass-through wrapper adds a hop and no value. If a caller must read the implementation to use it correctly, the interface is wrong.
- Name the bounded context before integrating two systems. Put an anti-corruption layer at every boundary you do not control. A database shared between contexts is a coupling decision, not a shortcut.
- Keep dependencies pointing one way. A cycle means a missing abstraction or a misplaced responsibility.
- Cross package boundaries through the public entry point, never a deep import.

## estimating and scoping

Estimate the next slice, not the quarter. Fixed date with variable scope beats fixed scope with a moving date. State the budget and the measurement before any optimization; a change with no before and after is a guess. A cut feature belongs on a written not-doing list so it is not re-proposed.

## complexity triggers

Nesting beyond three levels, a function you cannot summarize in a sentence, or a parameter list that keeps growing: refactor trigger, after pinning behavior with a test. Order for simplifying: delete, inline, deduplicate, flatten, then rename (renaming first hides duplication).

## delegating to other agents

A brief carries the goal, the files and constraints, the check that defines done, and the report format. One writer per file; two agents on the same file produce conflicting edits, not parallelism.
