# sources

Load for judging sources, verifying claims, quoting and citing.

## source quality

| type | weight | caution |
| --- | --- | --- |
| systematic review or meta-analysis of good studies | highest, if the included studies are sound | pooled weak studies stay weak |
| replicated peer-reviewed study | strong | check effect size and context |
| single peer-reviewed study | a finding, not a fact | replication rates vary by field; check sample and design |
| preprint with data | usable, labelled as not peer-reviewed | may change or be withdrawn |
| official statistics, statutes, standards, filings, primary documentation | authoritative for their scope | know the definitions and dates |
| expert commentary, quality journalism | useful for context and leads | trace to primary evidence |
| vendor material, marketing, advocacy | claims by an interested party | verify independently |
| forums, social posts, anonymous pages | anecdote or lead | never the basis for an empirical claim |

Field matters: randomized trials, cohort studies, benchmarks, historical archives and legal texts are different kinds of evidence; judge each by the standards of its field. Do not apply medical evidence ladders to history or law.

## evaluating a source

- Who produced it, with what expertise, funding and incentives?
- Method: sample and how it was drawn, comparison or control, measures, analysis, pre-registration where relevant, data and code availability.
- Effect size and uncertainty, not just "significant".
- Does it address limitations and counter-evidence? Do others cite it approvingly, critically, or as corrected?
- Is it current for the question? Has it been superseded, corrected or retracted?
- Does the cited claim match what the document actually says in context?

## verifying a claim

1. Find the primary source and read the relevant passage in context.
2. Check the method and limitations; check that the claim matches the result and its scope (population, setting, time).
3. Look for the counter-claim and for corrections or retractions.
4. Check whether independent sources agree.
5. Assign a verdict with reasons. If steps 1-3 fail, report "unverified" and the search path.

Keep two claims apart: **what a source says** ("the 2013 review rated practice testing high utility", high confidence once you have read it) and **whether the underlying thing is true** ("practice testing works", whose confidence depends on the review's design, age, replication and your reading of it). Log them as separate rows. Reading only an abstract or a summary supports "supported", never "confirmed".

Verdicts: **confirmed** (primary source read, matches), **supported** (credible secondary or partial evidence), **weak** (self-reported, interested party, small or unreplicated), **unverified** (could not trace or access), **contradicted** (credible sources say otherwise), **rejected** (no method, fabricated or irretrievable).

| claim (illustrative format) | source | date | method | verdict |
| --- | --- | --- | --- | --- |
| "X reduces Y by Z%" | trial report, n stated | year | randomized, preregistered | confirmed |
| "X is used by most teams" | vendor survey | year | self-reported, vendor-run | weak |
| "median speedup is 3x" | one benchmark, one machine | year | not replicated | unverified |
| a statistic with no source | blog post | year | none given | rejected |

A vendor's survey is weak evidence about its own product regardless of sample size. A benchmark is unverified until reproduced. "No method" cannot be checked, so it is rejected, not merely unverified.

## quoting and paraphrasing

- Quote only when the exact wording matters (definitions, legal text, a notable statement). Keep quotes short, verbatim, in quotation marks, with a locator. Do not alter wording inside quotation marks; mark omissions and insertions.
- Otherwise paraphrase in your own words and still cite. Close mirroring of sentence structure is not paraphrase.
- Do not reproduce long passages, full articles, lyrics or poems; summarize and point to the source.
- A quote you have not seen in the source text (only remembered) is not cited as a quote.
- Attribute secondary reports as such ("as cited in").

## citing

Match the requested style, and use one style per document. Examples:

```
APA 7:  Author, A. A. (2024). Title of the work. Journal Name, 12(3), 45-67. https://doi.org/10.xxxx/yyyy
BibTeX: @article{author2024title, author={Author, A.}, title={Title of the work}, journal={Journal Name}, year={2024}, doi={10.xxxx/yyyy}}
```

- Include a page, section or timestamp for direct quotes: (Author, 2024, p. 46).
- Prefer the DOI or a stable URL to a landing page; replace dead links with archived copies and say so.
- Include the retrieval date for pages that change.
- Cite only what you read. If you rely on a source you could not open, cite the thing you did read that reports it.
- Verify each reference exists (DOI resolves, title and authors match) before listing it.

## numbers and units

State units, currencies and reference years at the point of use, and convert deliberately. Percent versus percentage points, relative versus absolute risk, and mean versus median are common sources of misreading; say which. Show denominators. Re-derive calculations, preferably with code, rather than trusting a number in a source or in memory.

## time-sensitive facts

Search for the current value; report the as-of date and source; note when it was last updated. For laws and regulations, cite the current official text and jurisdiction. For software, cite the version and its documentation.
