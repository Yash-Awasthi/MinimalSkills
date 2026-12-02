# worked example: editing machine-sounding prose, and scanning a whole corpus

Load when you edit a draft that reads as generic, or want evidence for the prose rules. The "before" paragraph is **illustrative: I wrote it to contain the common patterns; it is not captured model output.** The linter is `scripts/prose_lint.py`; sources are in `evals/worked-example-src/`. Python 3.12.3.

## the before

> Great question! In this article, we will delve into the new webhook receiver. It is important to note that this robust solution leverages a cutting-edge approach to unlock seamless, reliable, and secure event processing.
> Additionally, the receiver may potentially help teams avoid duplicate events. Furthermore, it could be considered a crucial step in empowering developers to showcase more resilient integrations. Moreover, it underscores the importance of idempotency in the modern integration landscape.
> Overall, this is not just a fix, but a game-changing improvement that revolutionizes how you handle webhooks. I hope this helps! Let me know if you have any questions.

```
$ python prose_lint.py before.md
before.md: 101 words | tell hits 23 (227.7 per 1000 words)
  MEASURED             4  ['crucial', 'delve', 'showcase', 'underscores']
  opener/closer        5  ['great question', 'i hope this helps', 'in this article, we will', 'let me know if', 'overall,']
  throat-clearing      1  ['it is important to note']
  puffery              9  ['cutting-edge', 'empowering', 'game-changing', 'landscape', 'leverages', 'revolutionizes']
  not just X but Y     1  ['not just a fix, but ']
  connective padding   3  ['additionally', 'furthermore', 'moreover']
  hedge words per 100 words: 3.0
```

Read the paragraph as a reader: after 101 words you know the receiver exists and is "robust". You do not know what it does, what it prevents, what it costs or where it stops.

## the after (every sentence earns its place)

> The webhook receiver now handles each event once, even when the provider delivers it twelve times at the same moment. In a test with 12 simultaneous deliveries, the old check-then-act handler credited 60,000 cents instead of 5,000. The new handler inserts the event id under a unique key in the same transaction as the credit, so one delivery wins and the other eleven are ignored.
> It also rejects a request when the signature does not match the raw body, when the timestamp is more than 300 seconds off, or when the header is malformed. During a secret rotation it accepts either secret.
> What it does not cover: a handler that takes longer than the provider's timeout will still see retries, so slow work belongs on a queue. The tests run against SQLite; run the concurrency test against your own database before relying on it.

```
$ python prose_lint.py after.md
after.md: 146 words | tell hits 0 (0.0 per 1000 words)
  hedge words per 100 words: 0.0   em dashes per 1000 words: 0.0   sentence length mean / sd: 20.6 / 6.9
```

## what the rewrite did (and what it did not)

| move | example |
| --- | --- |
| led with the result | "now handles each event once", not "we will explore" |
| replaced abstractions with measured specifics | 12 simultaneous deliveries, 60,000 versus 5,000 cents (from the backend-api worked example) |
| said how it works in one sentence | unique key in the same transaction as the credit |
| listed the real rejection conditions | signature mismatch, 300-second timestamp window, malformed header |
| stated the limits | slow handlers still retry; tested on SQLite only |
| cut the praise, the hedging and the sign-off | nothing was lost: they carried no information |

The rewrite is **longer**, 146 words against 101. Cutting filler and adding facts are separate moves; the second is the one that makes the text useful. The facts in the rewrite came from a real test; if they had not existed, the right edit would have been to ask for them, not to invent them.

## scanning a whole corpus (dogfooding)

The same linter over the 90 prose files of this skill set (code blocks, tables and frontmatter skipped; 54,633 words):

```
4 tell hits (0.07 per 1000 words)
  design-ux/references/worked-example.md    puffery: seamless, supercharge     (quoting the generic page's own copy)
  devops-cloud/references/aws.md            puffery: unlocked                  ("an unlocked backend", meaning no lock)
  frontend-ui/references/design-tokens.md   puffery: robust                    (genuine; replaced with a plain statement)
```

Two hits were quoted examples and one was a different sense of the word, so only one was a real tell; I fixed it. A first version of the linter counted "may" and "could" as "stacked hedges" and flagged 39 hits, nearly all single, legitimate modal verbs. It now reports hedge density separately and counts only the patterns that are tells, which is the difference between a useful editing aid and a noisy one.

## limits

The linter finds patterns, not quality: a text can have zero hits and still be vague, wrong or padded with sentences that avoid every listed word. It cannot detect who wrote a text and must not be used for that. The measured word list reflects 2022 to 2024 models in biomedical abstracts. Style signals drift as models change, so re-read the guidance rather than treating any word list as current.
