# worked example: auditing this skill's own teaching claims

Load when you run a research task and want to see the protocol applied end to end, including its uncomfortable parts. The subject is the learning-science list I wrote in `teaching.md` in an earlier round. I searched the literature, built a claim ledger, ran `scripts/ledger_check.py`, and corrected the skill. Searches were run on 2026-11-29. Honest limits: I read abstracts, publisher and PubMed pages and summaries, not the full text of either monograph; the ledger says so, and that limit changes the verdicts.

## 1. frame

Question: do the techniques listed in `teaching.md` (retrieval practice, spacing, interleaving, worked examples then fading, cognitive load, "learning styles are unsupported") hold up against primary sources? Scope: claims as I stated them. Standard of evidence: a review in a major journal or better. Stopping rule: each claim is either traced to a source I read at some level, or marked unverified.

## 2. search, then read what carries weight

Two targeted searches found the primary reviews and their abstracts:

- Dunlosky, Rawson, Marsh, Nathan, Willingham (2013), "Improving Students' Learning With Effective Learning Techniques", *Psychological Science in the Public Interest* 14(1):4-58, doi 10.1177/1529100612453266. Ten techniques rated for utility.
- Pashler, McDaniel, Rohrer, Bjork (2008), "Learning Styles: Concepts and Evidence", *Psychological Science in the Public Interest* 9(3):105-119, doi 10.1111/j.1539-6053.2009.01038.x. Later reviews (a 2018 mini-review in *Frontiers in Psychology*, a 2023 review in *Frontiers in Education*) reach the same conclusion.

## 3. what checking found (three corrections to my own text)

| my earlier claim | what the source says | correction |
| --- | --- | --- |
| "Interleaving ... improves discrimination between methods", listed beside the strong techniques | interleaved practice, self-explanation and elaborative interrogation were rated **moderate** utility; only practice testing and distributed practice were rated **high** | now labelled promising, moderate utility |
| "Treat learning styles matching as unsupported" | Pashler et al. found no adequate evidence base for matching instruction to style preferences, and almost no studies used the crossover-interaction design needed. They did not say people lack preferences, nor that adapting to prior knowledge is useless | stated narrowly, with both limits |
| "worked examples then fading" and "limit simultaneous new elements" stated as facts | not searched in this audit | marked **unverified**: "commonly recommended", check a primary source before asserting |

A fourth point is about wording, not content: the spacing schedule "a day, several days, a week or more" was an illustration. The review supports distributed practice, not that schedule; it is now labelled as an illustration.

## 4. the ledger and its checker

`ledger.json` holds seven claims: four supported, three unverified (a ledger with honest gaps is a better ledger). Run:

```
$ python ledger_check.py ledger.json
7 claims | supported 4, unverified 3
WARN:  C1: 2 sources but only 1 independent origin(s); echoes count once
WARN:  C1: 'high' confidence from a single origin
WARN:  C2: 'high' confidence from a single origin
WARN:  C3: 2 sources but only 1 independent origin(s); echoes count once
WARN:  C3: 'high' confidence from a single origin
WARN:  C4: 3 sources but only 2 independent origin(s); echoes count once
0 error(s), 6 warning(s)
```

- **A press release that summarizes a study is not a second source.** C1 and C3 list the review and a university release about it; both share one origin and count once. C4 lists the 2008 review and two later reviews that cite it; those are two origins at most, and the later pair share an origin because they summarize the same literature.
- **Why no claim is "confirmed":** the checker enforces "confirmed needs a primary source read in full". I read abstracts only, so the honest verdict is "supported". The first draft of the ledger tried "confirmed" for C1; the checker rejected it in the deliberately bad ledger (below).
- **The "high confidence from a single origin" warnings are partly a false positive by design, and instructive.** C1 to C3 assert what the review *rated*; my confidence in that is high. The separate claim, that those techniques actually work, is not what the row asserts and would deserve its own, more careful row (review design, age, replication). The checker cannot tell the two apart, which is why the skill now says to log them separately.

## 5. a deliberately broken ledger, to test the checker

```
$ python ledger_check.py ledger_bad.json
9 claims | confirmed 2, supported 4, unverified 3
ERROR: C1: 'confirmed' needs a primary source read in full (read levels: ['abstract'])
ERROR: C2: source 'Improving Students' Learning W' missing locator
ERROR: C2: quote from 'Improving Students' Learning W' is over 15 words; paraphrase
ERROR: C4: time-sensitive claim has no as-of date
ERROR: C8: verdict 'confirmed' with no sources
WARN:  C9: 3 sources but only 1 independent origin(s); echoes count once
...
5 error(s), 8 warning(s)      [exit 1]
```

It catches the overclaimed verdict, the missing locator, an over-long quote, a time-sensitive claim with no as-of date, a verdict with no source at all, and three blog posts that are one press release. (Same rule as the frontend skill: a validator that has only said "clean" proves nothing, so it was run on a known-bad input.)

## 6. what to take from it

| habit | what it caught here |
| --- | --- |
| check each claim against the source you can read, including your own earlier claims | interleaving was overstated; learning styles was stated too broadly |
| log how much you read | "confirmed" became "supported" |
| count origins, not links | press release plus review is one origin |
| keep "what the source says" apart from "whether it is true" | the single-origin warnings |
| leave gaps visible | three claims stayed "unverified" instead of being quietly asserted |

## what this does not cover

Full-text reading of the reviews; the replication and criticism literature after 2013 (interleaving and the testing effect have a large later literature that was not searched); whether any of this transfers to a particular learner. A ledger organizes evidence; it does not make a weak literature strong.
