# prose

Load for editing, shortening, voice, summaries, updates and announcements, and for removing machine-sounding prose.

## edit in passes, in this order

1. **Purpose and reader**: does the piece do its job for this reader? Cut what does not serve it.
2. **Structure**: each section answers one question; headings are informative; the answer comes before the context.
3. **Paragraphs**: one idea each; the first sentence states it; split long ones.
4. **Sentences**: clear subject, verb and object; vary length; most under 25 words.
5. **Words**: delete what changes nothing; prefer the specific and the plain.
6. **Mechanics**: spelling, punctuation, units, links, consistency.

Editing words before structure wastes the pass. Do one pass per concern; a single read sees typos and misses the wrong order.

## machine-sounding prose: the tells and the fixes

Fluent models drift toward a recognizable voice, and readers notice and stop trusting it. What is known and what is folklore differ, so the evidence is labelled.

**Measured.** Kobak et al. (2024) compared vocabulary in 14 million PubMed abstracts and found excess use after LLM tools appeared: "delves" at 28 times the expected frequency, "showcasing" at about 10 times, "underscores" at about 11 times, and higher use of everyday words such as "crucial", "potential" and "findings". They estimated that at least 10% to 13.5% of 2024 abstracts had been processed with LLMs. Limits: biomedical abstracts, models of 2022 to 2024, and a population-level signal: **a word list cannot reliably say whether one text was written by a model**, and newer models drift away from old markers. Use the list to edit your own draft, never to accuse a writer.

**Commonly reported, not verified here.** The rest of the table comes from editing experience and widespread observation. Treat each as a prompt to ask "what specific thing am I trying to say?", not as a rule.

| tell | evidence | fix |
| --- | --- | --- |
| "delve", "showcase", "underscore", "crucial" and similar style words | measured (above) | use the plain verb, or say what it matters for |
| opening by restating the question or announcing the plan ("Great question", "In this article we will explore") | reported | start with the answer or the first fact |
| throat-clearing and signposting ("It is important to note that", "It is worth mentioning") | reported | delete; state the thing |
| puffery ("seamless", "robust", "leverage", "tapestry", "landscape", "game-changing", "unlock") | reported | say what it does and what it measured |
| reflexive triplets ("fast, simple, and reliable") and false balance | reported | keep only items that are true and useful; pick a side when the evidence does |
| "not just X, but Y" and "more than just" | reported | state Y |
| every paragraph ends with a tidy moral or a summary of itself | reported | end when the point is made |
| closing "In conclusion" restatement or an offer of further help | reported | cut, unless it adds a decision or next step |
| connective padding ("Additionally", "Moreover", "Furthermore") on every paragraph | reported | use the connective only where the logic needs it |
| bullet-chopped reasoning where an argument should flow | reported | write connected prose; lists are for parallel items |
| headers and bold sprinkled on short content | reported | remove structure the content does not need |
| em dashes as the default punctuation | folklore: no measurement found | comma, colon, period or parentheses; follow the house style |
| hedging everything ("may", "might", "could potentially") | reported | state what is known; mark the specific uncertainty once. A few modals are normal |
| vague attribution ("experts say", "studies show") | reported | name the source or cut the claim |
| uniform sentence length | reported | vary it; a short sentence after a long one |
| generic examples (a "user named John") | reported | a realistic, specific example from the domain |
| emoji or exclamation marks in technical writing | reported | remove unless the audience invites them |

`scripts/prose_lint.py` counts these patterns in a draft (skipping code, tables and frontmatter) and reports the measured words separately from the reported tells, plus hedge density, sentence-length spread and bullet share. In a measured example, an illustrative machine-style paragraph scored 23 hits (about 228 per 1000 words) and its specific rewrite scored 0, while the rewrite was **longer** (146 words against 101) because it carried numbers, conditions and limits. The goal is not evasion or brevity; it is to write like a person with something specific to say. Add a concrete number, name, example or consequence in place of each abstraction you cut. If nothing specific can be added, the sentence probably should go; if the facts are missing, ask for them instead of inventing them.

## cuts that always work

| pattern | fix |
| --- | --- |
| "in order to" | "to" |
| "due to the fact that" | "because" |
| "has the ability to", "is able to", "should be able to" | "can" |
| "utilize", "leverage" | "use" |
| "at this point in time" | "now" |
| "the implementation of" | "implementing", or a verb |
| "very", "really", "quite", "extremely" | delete or use a stronger word |
| "as mentioned above" | delete, or restate the fact |

## voice

- Active voice by default: "the worker retries the job". Use passive when the actor is unknown or unimportant.
- Present tense for how things behave: "the endpoint returns 404".
- Imperative second person for instructions: "run the migration".
- One term per concept; a synonym reads as a second concept.
- Prefer concrete verbs and nouns to abstractions (nominalizations).
- Match the register of the audience: an incident update is plain and calm; a launch post can have warmth; a spec is neutral.

## claims

| claim type | requirement |
| --- | --- |
| performance | the number, the unit, the environment, the date |
| compatibility | the versions tested |
| security | the threat model and what is out of scope |
| adoption or market | the source and the period |
| causal ("X caused Y") | the evidence, or soften to what was observed |

An unsourced number is a guess: cite it inline, label it an estimate, or delete it. Do not fabricate quotes or attributions.

## summaries

A summary is faithful before it is short. Preserve the source's decisions, numbers, owners, dates, caveats and open questions; add no claims that are not in the source; keep its emphasis. State the scope ("summary of the 12-page report, sections 1-4"). Lead with the conclusion, then the key support. Offer to expand specific parts instead of adding unrequested detail. If the source is ambiguous, say so rather than resolving it silently.

## status updates and messages

Lead with the state (on track, at risk, blocked, done), then what changed, what is next, and what you need from the reader and by when. Use dates, not "soon". One topic per message. Put the ask in the first lines and make it answerable (yes/no, a choice, a date).

## announcements and blog posts

Headline states the claim, not the topic. Opening paragraph gives the news and why the reader should care; the rest provides evidence, examples and a clear next step. Show real numbers, real screenshots or output, and honest limitations. Tell the story of the problem before the solution when readers do not yet feel it. Avoid superlatives you cannot back up.

## mechanics

- Serial comma consistently, or never; follow the house style.
- Numbers: follow the style guide; always use digits with units; put a space between a number and its unit (10 ms, 2 GB).
- Dates unambiguous (ISO 8601 or a spelled month); include the time zone for times.
- Link text describes the destination, never "here" or "click here".
- Capitalization, spelling variant (US or UK) and terminology consistent throughout.
- Headings in sentence case unless the house style differs; informative, not clever.
- Accessible by default: alt text on images, tables with header rows, no meaning carried by color alone.

## review

Read once for structure, once for sentences, once for mechanics. Then read it aloud or as the target reader and mark every spot where you stumble, skim or get bored; those are the next edits.

## sources

- Kobak, González-Márquez, Horvát and Lause, "Delving into ChatGPT usage in academic writing through excess vocabulary" (arXiv 2406.07016, 2024; later versions revised the lower bound from 10% to 13.5% of 2024 abstracts): excess-word analysis of PubMed abstracts, with "delves", "showcasing", "underscores" and "crucial" among the excess words.
