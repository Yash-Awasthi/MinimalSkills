# research-process

Load when planning and running an investigation, tracking sources, or reporting findings.

## plan

State: the question (one sentence), scope (domain, geography, time window), the decision it informs, the standard of evidence needed, and a stopping rule (when additional searching stops changing the answer). Break it into sub-questions that can be searched independently. Decide up front what would count as a disconfirming result.

## search method

1. **Several distinct queries per sub-question**: the technical term, the common-language term, the critique ("limitations", "criticism", "failed to replicate"), the survey or review, the primary data. Start broad with short queries and narrow. A single query returns the popular source, not the best one.
2. **Go to primary sources**: from an article, follow the citation to the study, filing, dataset or statute and read that. Use the original, not the summary of the summary.
3. **Read, do not skim snippets**: open the full text for sources that carry weight. Read the method and the limitations, not only the abstract.
4. **Search the citation graph both ways**: what this cites, and what cites this (including critiques and corrections).
5. **Check recency**: for fast-moving topics prefer recent sources and look for superseding ones; for settled topics, foundational sources matter more than the latest blog.
6. **Diversify**: independent teams, methods, countries, and where relevant opposing interests. Agreement among sources that share an origin is not corroboration.

Useful scholarly and data sources (when network access is available; the API examples below were not run in the sandbox that built this skill, so test them before relying on them): Google Scholar, OpenAlex, Semantic Scholar, Crossref (metadata and DOIs), arXiv and field preprint servers (label preprints), PubMed, Unpaywall for open copies, government statistical agencies, regulator and court databases, standards bodies, and the original documentation or repository for technical claims. Example queries:

```bash
curl -s "https://api.crossref.org/works?query.bibliographic=<terms>&rows=5&select=title,author,issued,DOI"
curl -s "https://api.openalex.org/works?search=<terms>&per-page=5"
```

## the claim ledger

Keep a running table so nothing in the final answer lacks a home. `scripts/ledger_check.py` validates a ledger kept as JSON: every source needs a locator, date, id, origin, kind and how much of it you read; "confirmed" requires a primary source read in full; quotes over 15 words are rejected; time-sensitive claims need an as-of date; and several sources that share an origin count once. Errors fail the run; warnings (a "high" confidence resting on one origin) are for judgment.

| claim | source (author, title, date) | locator | evidence type | independent? | confidence | notes (limits, conflicts) |
| --- | --- | --- | --- | --- | --- | --- |

Mark which claims carry the conclusion; verify those hardest. Record excluded sources and why (a short decision log), so the work can be audited.

## source laundering and other traps

- **Echo chambers**: many pages citing one origin. Trace to the origin and count it once.
- **Citation without support**: the cited paper does not actually say that. Check the claim against the cited text.
- **Abstract vs. results**: abstracts overstate; confirm in the results and limitations.
- **Retractions and corrections**: check the publisher page, Retraction Watch and the DOI record before relying on a paper.
- **Predatory or low-quality venues**: unfamiliar journals, no editorial process, rapid acceptance; check indexing and reputation.
- **SEO and AI-generated pages**: generic prose, no author, no primary links, affiliate framing. Discount heavily.
- **Cherry-picked statistics**: check the denominator, time window, definition and base rate.
- **Survivorship and selection**: whose data are missing?
- **Out-of-date material**: laws, prices, versions, guidelines; find the current text.
- **Quotes and attributions that circulate widely**: verify against the original before repeating.

## reasoning about evidence

Ask what would have to be true if the claim were true, and look for it. Separate correlation from causation, and observational from experimental evidence. Look at effect sizes and uncertainty, not only significance. Consider base rates and prior plausibility. Distinguish "no evidence found" from "evidence of absence". When experts disagree, identify the crux: different data, different definitions, different values, or different time horizons.

## literature review shape

1. Question and scope (why it is open now).
2. Method: where you searched, query strings, inclusion and exclusion rules, how many screened and included. A reader who cannot repeat the search cannot trust the themes.
3. Themes (a few), each with the claim, the supporting sources, the strength of evidence and where sources disagree.
4. Gaps: what no included source covers, stated as a limit.
5. Conclusion: what the evidence supports, with confidence, and what would change it.

A review with no disagreement and no gaps has probably not engaged with the literature.

## reporting

- Lead with the answer in a sentence or two, then the support.
- State confidence and why. Separate "sources say" from "I infer".
- Name the main caveat and the strongest counter-argument.
- Give dates and locators; link sources.
- Keep length proportional to the question. A simple factual question gets a short answer with a source.
- Say what you did not check and what you would do next with more time.
