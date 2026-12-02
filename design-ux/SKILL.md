---
name: design-ux
description: "Set visual direction and UX for interfaces and audit them: design brief, tokens, type and spacing scales, color and contrast, motion, component states, task flows, forms, empty/error/loading states, microcopy, accessibility, and Apple platform patterns. Use when deciding how an interface should look, feel and flow, or when reviewing a UI against those standards. Use alongside frontend-design for a full page build and frontend-ui for implementation. Not for brand strategy or positioning (strategy-product)."
---

# design-ux

Good interface work is decisions, made on purpose, for a specific person doing a specific task. Capable models default to a recognizable generic look (soft gradients, a stock sans, card grids, centered everything) because it is the average of everything. The fix is a brief, a system and a critique of the rendered result, not more decoration.

## route

- tokens, type, spacing, color, contrast, motion, component states -> references/design-system.md
- choosing and applying a visual direction, avoiding generic output -> references/styles.md
- flows, forms, states, microcopy, navigation, usability review -> references/ux.md
- iOS, iPadOS, macOS, watchOS, tvOS, visionOS surfaces -> references/apple-hig.md
- the same product designed generically and specifically, gated, audited and critiqued from real screenshots -> references/worked-example.md
- the token gate -> scripts/design_gate.py
- how to test this skill itself -> evals/README.md

## rules that matter

1. **Priority: usability and accessibility, then clarity of hierarchy, then brand expression, then decoration.** A branded page that fails contrast or cannot be operated by keyboard is not done.
2. **Start from a brief, not a style.** Who uses this, what task, in what context (device, light, attention, stress), what should it feel like, what must it never do. A style name chosen before the brief is a costume.
3. **Make the system before the screens.** Tokens (color roles, type scale, spacing, radius, elevation, motion) first; one representative screen end to end; then the rest. Styling screen by screen produces five radii and three shadows.
4. **Commit and be specific.** Pick one distinctive typeface pairing and a restrained palette with a clear accent; use real content, not lorem ipsum; let one element carry the composition. Reject the first default you reach for and ask what would be specific to this product.
5. **Judge the rendered image.** Render at 390px, 768px and 1024px and look. Never grade a design from code or tokens. A model reviewing its own page tends to approve it; use the checklist and the measurements, and name concrete defects. In the worked example the first render of a page I considered good had wrapped port names, and my fix for that broke the headline: two real defects found only by looking, one of them introduced by the repair, so re-render after every fix.
6. **Measure what can be measured.** Contrast on computed colors (4.5:1 body, 3:1 large text and UI boundaries), horizontal overflow equal to zero, tap targets large enough, focus visible, text readable at 200% zoom and large OS text sizes. Run `scripts/design_gate.py` on the tokens and the frontend-ui `page_audit.py` on the rendered page (with `--dark` for the dark theme); compute by hand what they skip (text over gradients and images).
7. **Hierarchy is a budget.** One focal point per view, three levels of emphasis at most, built from size, weight, color and position in that order. If everything is emphasized nothing is.
8. **Design every state**: default, hover, focus-visible, active, disabled, loading, empty, error, success, and long or missing content. A screen shown only in its ideal state is half designed.
9. **Never rely on color alone**, never remove the focus ring without replacing it, honor `prefers-reduced-motion` and color-scheme, and keep text real (selectable, scalable), not baked into images.
10. **A named style never waives the gates.** Glass, brutalism and neumorphism all fail contrast easily; adjust the style, not the ratio.
11. **Do not clone a living product or trade dress.** Take the principles (density, hierarchy, tone) and make something original.
12. **Copy is design.** Labels, errors and empty states carry the experience; write them as part of the work.

## working loop

1. **Brief**: user, task, context, tone words (three), constraints (brand assets, platform, accessibility needs, content volume). Ask for one reference if there is none.
2. **Direction**: pick the type pair, accent, radius family, density and motion character, with a one-line rationale each.
3. **System**: define tokens; write them down once.
4. **Representative screen**: build it with real content and all states; render it.
5. **Critique**: run the checklist below on screenshots, list concrete defects (collisions, ragged alignment, weak hierarchy, cramped rows, orphan labels, low contrast), fix, re-render. "Looks good" is not a result.
6. **Extend** to the remaining screens using only tokens. Re-check at three widths.
7. **Report** with screenshots, gate values and what was not checked.

## critique checklist (apply to the rendered screenshot)

- Where does the eye land first, and is that the right thing?
- Can I state the primary action in two seconds?
- Is spacing consistent: related things close, unrelated things apart?
- Do text sizes form a scale, or are there accidental in-between sizes?
- Does anything collide, truncate, overflow, or sit misaligned by a few pixels?
- Do states exist (hover, focus, disabled, empty, error)?
- Contrast of muted text, placeholders, borders and text over images?
- Does it still work at 390px, with long text, with 200% zoom?
- What looks like a template default, and what would make this one specific to its product?

## decide

| situation | do |
| --- | --- |
| client has a brand system | extend it; do not replace it |
| no system exists | define roles, one type pair, one spacing base |
| dense data surface | compact spacing, tabular numbers, strong alignment, restrained color |
| style conflicts with contrast | keep contrast, adjust the style |
| dark mode requested | a designed second palette, tested for contrast, not an inversion |
| motion requested | short, purposeful, transform and opacity, reduced-motion fallback |
| no brand assets or direction | ask for one reference or a few adjectives |
| accessibility conflicts with the proposed design | surface the conflict; propose an alternative; do not drop the label |
| request is to copy a product | decline the clone; offer the underlying direction |

## done means

- screenshots at three widths and the states shown; defects found and fixed are listed
- gates with values: overflow 0, contrast ratios for text, muted text and borders in each theme, target sizes, focus visibility
- one accent, one type pair, one radius family, one spacing base (or a stated reason otherwise)
- real content and real copy; no placeholder text
- what was not checked is stated (real device, screen reader, other locales)
