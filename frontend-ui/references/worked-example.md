# worked example: auditing a rendered page (real run, with screenshots)

Load when you build or review UI and want to see what verification in a real browser finds, or how far it goes. Everything below ran in a sandbox with Chromium driven by Playwright. The page is a small invoice screen written for this exercise with common defects; `scripts/page_audit.py` is the tool; sources and screenshots are in `evals/worked-example-src/`.

## the defective page

Source-wise it looks ordinary: a header with links, a heading, two lines of gray text, a table, a form, a button, an image, a late-inserted notice. Nothing in the markup is exotic. Open it in a browser at 390px and it is visibly broken (see `bad_390.png`: the full-page capture is **816px wide for a 390px viewport**; the nav links are tiny, the captions are faint, the Export button is pale, the icon button is an unlabeled dot).

## step 1: audit the first version

```
$ python scripts/page_audit.py bad.html --shots shots
- [390]           horizontal overflow 426px (offenders: table, tbody, tr, th)
- [768]           horizontal overflow 48px (offenders: img)
- [390,768,1024]  console error: failed to load config.json
- [390]           layout shift CLS 0.12 (good is 0.1 or less)
- [768]           layout shift CLS 0.13 (good is 0.1 or less)
- [390,768,1024]  low contrast: p.muted "Totals update every nigh..." 2.85:1 (needs 4.5)
- [390,768,1024]  low contrast: p.cap "Last sync: 3 minutes ago" 2.32:1 (needs 4.5)
- [390,768,1024]  low contrast: button.primary "Export" 2.39:1 (needs 4.5)
- [390,768,1024]  no accessible name: input / select / button
- [390,768,1024]  1 image without alt attribute; 1 image without reserved space
- [390,768,1024]  html has no lang attribute; page has no title; no viewport meta tag
- [390,768,1024]  no visible focus indicator: Home, Invoices, Settings, Export, input, select, icon button
- [390,768,1024]  tap target under 24px: links 34x15, 46x15, 47x15; input 185x21; select 55x19
bad.html: 28 issue(s) across widths 390,768,1024   [exit 1]
```

## what the findings teach

| finding | why it only shows in a browser |
| --- | --- |
| overflow differs by width: the table breaks 390px, the 800px image breaks 768px, 1024px is fine | layout depends on the viewport; checking one width misses the others |
| CLS 0.12 at 390px and 0.13 at 768px but under the 0.1 line at 1024px | the same late banner shifts less content on a wide layout |
| contrast 2.85:1, 2.32:1, 2.39:1 against a 4.5:1 requirement | colors look "fine" in code; the ratios come from rendered values |
| no focus indicator: `*:focus{outline:none}` with nothing in its place | invisible to anyone not tabbing through the page |
| tap targets 15px tall | tiny at a glance in a screenshot, easy to miss in CSS |
| controls with no accessible name | a placeholder is not a label and option text is not a name |

## step 2: fix, then audit again

The fixes: viewport meta, `lang`, `title`; the table in its own `overflow-x:auto` container and `max-width:100%; height:auto` on the image; darker text colors (the muted gray goes to `#595959`, the button to `#1a56c4`); `:focus-visible` outline instead of removing it; 44px minimum tap targets; real `<label>`s and an `aria-label` on the icon button; `width`/`height` on the image; and a reserved-height region for the late notice so nothing moves when it arrives.

```
$ python scripts/page_audit.py good.html --shots shots
good.html: 0 issue(s) across widths 390,768,1024   [exit 0]
```

`good_390.png` fits the 390px viewport with no sideways scroll.

## step 3: why a clean audit is not "done"

Look at `good_390.png`. The audit says zero issues, and still: the form wraps awkwardly ("Search" and "Status" labels beside oversized controls), and the table's last column is cut off by its scroll container with nothing that tells a user it scrolls. Those are design decisions a mechanical check cannot judge. The audit is the floor; the screenshot and your own eyes are the ceiling.

## the validator had a bug, and testing it on a known-bad page found it

The first version of the tool reported 27 issues on the bad page. The page has an unlabeled `<select>`, and the tool missed it: it treated the options' text ("All", "Open") as the control's accessible name. Running it against a page with a known set of defects made the gap visible; the fix excludes option text for `input`, `select` and `textarea`, and the bad page now yields 28 issues. The tool is then tested against both pages (5 tests: good page clean; overflow flagged at 390px for the table; every defect category flagged; contrast numbers equal the known 2.85:1 and 2.32:1; exit status 0 and 1). General rule: **a validator that has only ever said "clean" proves nothing**; check it on something you know is broken.

## limits of what was measured

Synthetic page, one browser engine, three widths, no real network, no screen reader, no real-user data. Text over images and gradients is skipped for contrast. Core Web Vitals from a lab run are indicative; field data decides.
