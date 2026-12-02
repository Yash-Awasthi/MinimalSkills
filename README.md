# MinimalSkills

16 skills for coding agents. Flat layout, one folder per skill.

```
<skill>/SKILL.md          entry point: route, rules, working loop, decide, done means
<skill>/references/*.md   depth, opened only when a route line sends you there
<skill>/evals/            trap tasks and rubric (optional, run with eval-harness)
<skill>/scripts/          small checks used by a skill's worked example
eval-harness/             shared runner for the skill evals
```

Each skill keeps any edit inside its `## working loop`: locate, propose, predict,
apply, verify, regress, report. Claims are backed by a command, file or source.

## Skills

| domain | skill |
| --- | --- |
| write, review, debug, test, ship code | engineering-craft |
| build or secure an LLM system | ai-agents-orchestration |
| endpoints, schema, migrations, auth | backend-api |
| deploy, provision, operate infra | devops-cloud |
| authorized security testing, audit | security-operations |
| web ui, state, performance, seo | frontend-ui |
| visual system, style, platform guidelines | design-ux |
| third-party api, saas automation, workflow | platform-general |
| dataset, model, pipeline | data-ml |
| mobile app, store release | mobile-apps |
| docs, changelog, slides | writing-docs |
| image, video, audio asset | media-creative |
| roadmap, prioritization, launch | strategy-product |
| contract, wallet, chain | web3-blockchain |
| sources, citations, teaching | research-education |
| terse voice plus smallest working diff | ponycave |

## Evals

`<skill>/evals/tasks.json` holds trap tasks with a yes/no rubric. Run them with
`eval-harness/harness.py`; see `eval-harness/README.md` and each skill's
`evals/README.md`. A task is evidence of direction, not a benchmark score.

## Adding a skill

Copy the folder shape: a `SKILL.md` with frontmatter `name` and `description`,
route lines to `references/`, and a `## decide` table. Add evals only when a
failure is worth pinning.
