# eval-harness

Measure whether a skill changes model behavior. Two conditions (no skill, skill loaded), several runs per task, blind rubric grading, paired bootstrap interval.

```bash
# 1. run (k runs per task per condition)
python harness.py run    --skill ai-agents-orchestration --model-cmd "python examples/anthropic_adapter.py" --k 3
# 2. grade with a judge model (use a different or stronger model than the one under test if you can)
python harness.py grade  --skill ai-agents-orchestration --model-cmd "python examples/anthropic_adapter.py"
# 3. report
python harness.py report --skill ai-agents-orchestration
```

Layout: `<name>/evals/tasks.json` holds tasks and rubrics. Outputs go to `runs/<name>/<task>/<condition>/<i>.txt` and `.grade.json`. Run from this repo's root; `--skills-dir` defaults to `.`.

Model protocol: any command that reads `{"system","prompt"}` JSON on stdin and prints text. `examples/stub_model.py` is a fake used to test the plumbing: `--model-cmd "python examples/stub_model.py"`.

Honest limits: the judge is a model and can be wrong, so hand-check a sample of graded items; few tasks give wide intervals; rubric items reward mentioning things, so write `must_not` items for the failures you care about; the skill condition loads SKILL.md and all references at once, which is an upper bound on what an agent that loads references on demand would see (use `--no-refs` to see SKILL.md alone).
