# docs

Load for READMEs, reference, tutorials, how-tos, runbooks, ADRs, changelogs, migration guides, docs-as-code and docs written for AI readers.

## four types, never mixed

| type | reader state | shape | test |
| --- | --- | --- | --- |
| tutorial | learning | one guided path, numbered steps, visible results early | a beginner finishes and is not lost |
| how-to | has a goal | prerequisites, steps, how to verify | the goal is reached |
| reference | needs a fact | every option, type, default, error; consistent shape | complete and accurate against the code |
| explanation | wants the why | prose, trade-offs, history, alternatives | a decision becomes legible |

A page that teaches and also lists every flag serves neither reader. Link between types rather than blending them.

## README

```markdown
# name

One sentence: what it does, for whom.

## Install
## Quickstart        (one example that runs as written and shows a result)
## Usage / Configuration  (table: option, default, effect)
## Contributing / Support
## License
```

- The first screen decides whether the rest is read: name, what it does, install command. Badges and logos below, not above.
- Quickstart is copied, not read: test it in a clean directory on a clean machine or container.
- State prerequisites and supported versions. Show what success looks like (expected output).
- Screenshots or demos after the quickstart, with alt text. Keep the README an entry point; link to deeper docs rather than inlining them.
- Troubleshooting: the handful of errors a newcomer actually hits, with the fix.

## reference

One entry per item: name, type, default, effect, constraints, example, errors. Generate from the source of truth (schema, types, OpenAPI, docstrings) so it cannot drift; hand-written references go stale within a release. Include error codes with causes and recovery steps. Version it. Put search and anchors where readers need them.

## tutorials and how-tos

- Start with what the reader will have built or achieved, and what they need first.
- Each step is one action with its expected result. Show the command and the output.
- Do not explain everything en route; link to explanation. Do not skip steps the reader cannot infer.
- End with verification and next steps.
- Test by following it cold, on a fresh environment, preferably by someone who did not write it.

## runbooks

```
symptom:    what the alert or user sees
impact:     who is affected, how badly
check:      the command that confirms the cause, with expected output
action:     the ordered fix; the rollback if it fails
escalate:   who, when, with what context
```

Written for an on-call engineer at 3am: imperative steps, copy-paste commands, no history or theory, tested in game days. Link dashboards and logs. Review after every incident.

## ADRs (decision records)

```
status:        proposed | accepted | superseded by NNNN
context:       the forces and constraints, brief
options:       what else was considered and why not
decision:      what we chose
consequences:  what gets easier, what gets harder, what changes
```

One page, numbered, dated, stored with the code. Superseded records stay and are marked.

## changelog and release notes

Keep a Changelog shape, newest first, ISO dates, versions linked:

```
## [1.4.0] - 2026-03-04
### Added
- Export invoices to CSV (#4821)
### Changed
### Deprecated
### Removed
- `--fast` flag; use `--parallel`
### Fixed
- Duplicate line when a discount was applied twice (#4830)
### Security
```

Describe user-visible changes in terms of the user, one line each, with a link to the issue or PR. Omit empty sections, internal refactors and invisible dependency bumps. A breaking change states the migration in the same entry. Release notes for humans group by theme and lead with what matters most; the changelog is the complete list.

## migration guides

Name the versions (from, to) and who is affected. List breaking changes, each with: what changed, why, how to detect that you are affected, the before and after code, and the order of steps. Provide a codemod or checklist when possible, a rollback path, and the deprecation timeline.

## architecture and design docs

Open with the problem, goals and non-goals; then the proposed design with a diagram; then alternatives considered, risks, rollout and rollback, and open questions. Write them so a reviewer can disagree with a specific sentence. Decisions get recorded as ADRs.

## docs as code

- Store docs with the source; review them in PRs; update them with behavior changes.
- Lint prose and links in CI (a markdown linter, a style linter such as Vale, a link checker). One style guide, enforced.
- Build code samples from tested files and include them by reference, or test them in CI, so they cannot rot.
- Version docs for versioned products; label deprecated pages; set an owner and a review date on each page; delete or archive pages nobody owns.
- Generate reference material; never hand-edit generated output.
- Keep diagrams as source (text-based or exported from a committed file) next to the rendered image.

## writing for AI agents (AGENTS.md and similar)

Files that coding or research agents read at the start of a task are documentation with a very literal reader. `AGENTS.md` is an open, tool-agnostic Markdown format for this ("a README for agents"): the site launched in August 2025, OpenAI reported more than 60,000 adopting projects in December 2025 when it contributed the format to the Linux Foundation's Agentic AI Foundation, and tools including Codex, Cursor, Jules, Copilot, Gemini CLI and VS Code read it. File naming still depends on the tool: Claude Code by default looks for `CLAUDE.md`, so check which file your tools load (some can import one from the other).

- Put the highest-value, least-obvious facts first: how to build, test and run (exact commands), repo layout, conventions, and "do not" rules with reasons.
- Prefer concrete instructions and examples over principles; state which commands are safe and which require confirmation.
- Keep it short and current. Everything in it is loaded into every task; stale or contradictory instructions cost more than none.
- Do not include secrets. Treat instructions as trusted configuration: only people with write access to the repo should be able to change it.
- Link to deeper docs instead of pasting them. Make markdown structure clean so a tool can extract sections.
- For public docs, consider clean, crawlable pages with stable URLs and tested examples; a plain-text index such as `llms.txt` is a proposed convention whose adoption by AI providers was not verified here.

## ownership and freshness

Every page has an owner and a last-reviewed date. Link rot and stale versions are tracked like bugs. When a doc is wrong, fix it in the same change that you notice it, or file it with the evidence.

## sources

- OpenAI, "OpenAI co-founds the Agentic AI Foundation under the Linux Foundation" (9 December 2025): AGENTS.md released August 2025, adopted by more than 60,000 open-source projects, donated to the foundation. InfoQ (August 2025) and an arXiv study of AI context files in 466 open-source projects (Claude Code searches `CLAUDE.md` by default; AGENTS.md as an open convention).
