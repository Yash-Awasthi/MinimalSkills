# evals for ai-agents-orchestration

Purpose: measure whether loading this skill changes answers on tasks where models commonly go wrong. These are trap tasks with objective rubric items, not a benchmark.

## how to run

Use the shared harness at the repository root (`eval-harness/README.md`):

```bash
python eval-harness/harness.py run    --skill ai-agents-orchestration --model-cmd "<your command>" --k 3
python eval-harness/harness.py grade  --skill ai-agents-orchestration --model-cmd "<your command>"
python eval-harness/harness.py report --skill ai-agents-orchestration
```

Conditions: `baseline` (no skill) versus `skill` (SKILL.md plus its references loaded as context). Graders see responses without knowing the condition.

## reading the result

Ten tasks is a smoke test: it can show a large effect and cannot rank small ones. Report the mean rubric score per condition with the paired bootstrap interval from `report`, and read the individual transcripts for tasks where the skill did not help. A task where baseline already passes is not evidence against the skill; it is a task to replace with a harder one. Add a task whenever you see a real failure.

## adding tasks

Append to `tasks.json`. Each rubric item must be answerable yes or no from the response text alone. Prefer one trap per task, and include both `must` and `must_not` items so both under- and over-correction are caught.
