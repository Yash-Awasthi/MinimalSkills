---
name: writing-docs
description: "Write and edit prose that people use: READMEs, reference and API docs, tutorials and how-tos, runbooks, ADRs, changelogs and release notes, migration guides, blog posts and announcements, status updates, summaries, slide structure, and files written for AI agents (AGENTS.md style). Covers structure, editing, plain voice, removing machine-sounding prose, claims discipline, docs-as-code and format conversion. Use whenever the task is to produce or improve written material in the reply or as markdown. Not for .docx files (docx skill), shared editable documents (docs skill), or visual page design (design-ux)."
---

# writing-docs

Writing is a tool for a reader to do something: run a command, decide, understand, remember. The failure modes are a reader who is never named, structure that follows the writer's thinking instead of the reader's task, claims nobody can check, and prose that sounds like a machine wrote it. Frontier models write fluent text by default, which makes it easy to produce polished emptiness. Specificity is the cure.

## route

- READMEs, reference, tutorials, how-tos, runbooks, ADRs, changelogs, migration guides, docs-as-code, docs for AI readers -> references/docs.md
- editing and shortening, voice, removing machine-sounding prose, claims, summaries, updates, announcements -> references/prose.md
- format conversion, slide structure, diagrams -> references/formats.md
- a measured before/after edit and a scan of this skill set's own prose -> references/worked-example.md
- the prose linter (an editing aid, not an AI detector) -> scripts/prose_lint.py
- how to test this skill itself -> evals/README.md

## rules that matter

1. **Priority: accuracy, then the reader's task, then brevity.** A short wrong sentence loses.
2. **Name the reader and the job first.** Who reads this, what do they know, what will they do next, how much time do they have? Put that in the first line of your plan, and order the content in the order the reader needs it. A doc for two audiences is read by neither; split it.
3. **Lead with the answer.** Conclusion, decision, command or result first; context after. A reader who stops after the first paragraph should still have what they need.
4. **One kind of doc at a time.** Tutorial (learn by doing), how-to (finish a task), reference (look up a fact), explanation (understand why). Mixing them serves no one at the moment of need.
5. **Every claim is checkable.** A number carries a unit, a date and a source; a benchmark carries its setup; compatibility names the tested version; a security statement names the threat model. Unverified claims are marked or cut. Never invent statistics, quotes, URLs or names.
6. **Run what you document.** Every command and code sample is executed before it is called working. If you cannot run it, label it untested. Examples are copied from real output.
7. **Be specific.** Concrete nouns, real names, real numbers, real examples. Replace "improves performance" with what, by how much, measured how.
8. **Write plainly.** Short, direct sentences; active voice by default; present tense for behavior; second person for instructions; one term per concept; define a term once and use it consistently.
9. **Cut what does not change the reader's understanding or action**: preamble, throat-clearing, restating the question, summary paragraphs that repeat, hedges stacked on hedges, and promotional adjectives. Run `scripts/prose_lint.py` on a draft as an editing aid; a few of its word signals are measured (Kobak et al. 2024), the rest are reported tells, and none of it can tell you whether a person or a model wrote a text, so never use it to accuse anyone.
10. **Keep docs next to the thing they describe** and update them in the same change as behavior. A stale doc is worse than none because it is believed.
11. **Respect the owner's voice and house style.** Edit toward their intent; match their conventions. Do not flatten a distinct voice into generic prose.

## working loop

1. **Frame**: reader, task, doc type, length budget, what they will do after reading.
2. **Gather facts** from the source of truth (code, config, tickets, data). Do not write from memory for anything that can change.
3. **Outline by the reader's steps**, then draft the answer-first version.
4. **Verify**: run the commands, check the links, confirm each number against its source.
5. **Edit in passes** (structure, then paragraphs, then sentences, then mechanics), one concern per pass (references/prose.md).
6. **Read as the reader**: follow your own instructions from a clean state; skim only the headings and first sentences and check that the doc still makes sense.
7. **Report** what you wrote or changed, what you verified, what you left unverified, and questions only the owner can answer.

## decide

| situation | do |
| --- | --- |
| the reader is an expert | cut the tutorial scaffolding; give reference and the non-obvious |
| the reader is new | one working path first, concepts later, no assumed vocabulary |
| a page covers several tasks or audiences | split by task; keep stable URLs and redirect old ones |
| behavior changed | update the doc in the same change; mention the version |
| a number has no source | cite it, label it an estimate, or delete it |
| a claim about performance or security | give method and scope, or soften to what is known |
| the draft sounds generic or inflated | add specifics, cut adjectives, and remove the machine-prose tells in prose.md |
| asked to summarize | preserve decisions, numbers, owners and dates; add nothing new |
| the tone conflicts with the audience | ask once, then proceed |
| the document will be read by an AI agent | write for it too (references/docs.md, AI readers) |

## done means

- the first screen tells the reader what this is, who it is for and what to do
- every command and sample was run, or is labelled untested; links resolve
- claims carry source, date and units; unverified claims are marked or removed
- structure matches the reader's task; no section duplicates another
- the edit passes were done; no filler, no unexplained jargon, consistent terms
- the report states what was verified and what was not
