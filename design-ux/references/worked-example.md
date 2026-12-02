# worked example: the same product, designed generically and then specifically

Load when you set visual direction or review a UI and want to see the whole loop: brief, system, gates, audit, critique of real screenshots, fix, re-render. The product is fictional ("Freightbook", a ledger for small freight forwarders). Everything ran in a sandbox with Chromium; fonts (Bitter, DM Sans, DejaVu Sans Mono) were installed locally and the pages carry fallbacks. **The visual critique is my own judgment, written by a model; it is not user research.** Sources and screenshots are in `evals/worked-example-src/`.

## the brief (before any style)

User: operations staff at a forwarder running 20 to 400 containers a month, doing dense data entry daily. Task: know which containers are about to cost demurrage, and when. Context: desktop, long sessions, some phone checks. Tone: precise, calm, trustworthy. Never: playful, vague, decorative. A style name chosen before this would have been a costume.

## version A: the generic default

Purple-to-blue gradient hero, centered white headline ("Supercharge your freight workflow"), three identical cards with emoji icons ("Lightning fast", "Secure by design", "Seamless integrations"), gray text, rounded everything. See `generic_1024.png`.

Token gate (`python design_gate.py tokens_generic.json`):

```
[FAIL] muted on bg          2.43:1 (needs 4.5)
[FAIL] accent_fg on accent  4.23:1 (needs 4.5)   button label
[FAIL] input_border on bg   1.18:1 (needs 3.0)
[FAIL] type scale [12,14,16,18,24,30,36,60]: irregular step 36->60 (1.67 against a 1.20 median)
-> 4 failure(s)
```

Rendered-page audit (`page_audit.py generic.html`): 4 issues, among them 11px of horizontal overflow at 390px, the button label at 4.23:1, the footer at 2.43:1 and the card text at 2.54:1. The audit skips text over the gradient, so I computed it: the white subtitle at 80% opacity measures **3.29:1 at the purple end and 2.92:1 at the blue end** of the hero, below 4.5:1. The page also ignores dark mode.

Critique of the screenshot: the first-glance read is "a SaaS template". Nothing on the page says freight; the headline, subtitle and cards could belong to any product (swap one noun and it ships). Three equal cards give no hierarchy. The faint card text is hard to read. "workflow" sits alone on the second headline line.

## version B: specific to the product

Decisions, each with a one-line reason:

| decision | reason |
| --- | --- |
| warm paper background, near-black ink, one rust accent | calm, document-like, and the accent is reserved for the thing that costs money: demurrage |
| Bitter (slab serif) for headings, DM Sans for UI, a monospace for container ids and dates | a ledger voice; numbers align in columns and read as identifiers |
| asymmetric two-column layout: claim and call to action on the left, a real sample ledger on the right | the product is shown, not described |
| the "free time ends" countdown as the memorable detail | it is the one thing the product knows that a generic tool does not |
| meaning in words ("1 day left"), accent only for emphasis | color alone never carries state |

Token gate (`python design_gate.py tokens_specific.json`): every contrast pair passes in both themes (body 15.59:1, muted 6.52:1, rust button label 5.98:1, input border 3.65:1; dark theme 15.36:1, 7.93:1, 7.76:1, 4.76:1). The first run flagged **my own** type scale (`[13,16,20,25,31,39,61]`, step 39 to 61 at 1.56 against a 1.25 median). I added the missing step (49) rather than waving it off, and it passed: `[13,16,20,25,31,39,49,61]`, steps 1.23 to 1.26.

Rendered-page audit (390px and 1024px, light and `--dark`): 0 issues in each run.

## the critique loop on real screenshots (two defects, one of them mine twice)

First render, `specific_1024.png` at that stage: the port names wrapped to three lines ("Nhava / Sheva / (INNSA)"), making those rows ragged and cramped. The audit said 0 issues; the screenshot showed the problem. Fix 1: keep the port name on one line and put the UN/LOCODE on its own muted line, and narrow the left column to make room. Re-render: the rows were clean, but the narrower column broke the **headline** into "Every / container, one / ledger.", a worse defect than the one fixed. Fix 2: restore the column ratio, shrink the fixed columns in the ledger instead, and add `text-wrap: balance`. Re-render: headline on two clean lines, rows even, nothing cramped. The phone layout (`specific_390.png`) re-flows each row into two lines with no overflow, and the dark theme (`specific_dark_1024.png`) is a designed second palette, not an inversion.

Lessons: the mechanical checks passed throughout and still missed both defects; a fix needs a re-render because it can break something else; and judging the rendered image is a loop, not a step.

## what a model cannot settle here

Whether forwarders prefer this to the generic version (that needs real users), whether the serif and mono combination feels trustworthy to this audience, whether the rust accent reads as "urgent" or as "error" across cultures, and how the page behaves with a screen reader (not run). The fonts used exist in this sandbox; on a user's machine the fallbacks (Georgia, system-ui, monospace) apply and the layout should be re-checked.

## the pattern to copy

1. Write the brief. 2. Choose type, one accent, density and one product-specific detail, each with a reason. 3. Define tokens and run the gate. 4. Build one screen with real content and all states. 5. Run the audit, compute what it skips by hand. 6. Look at the screenshots at three widths and in dark mode; name concrete defects. 7. Fix, then re-render and look again.
