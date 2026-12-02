# design-tokens

Load for tokens, theming, layout mechanics, accessibility basics and browser verification. Visual direction and taste live in design-ux and frontend-design; this file covers the mechanics that keep a UI consistent when content, widths and themes change.

## tokens

```css
:root {
  color-scheme: light dark;
  --fg: oklch(0.2 0 0);
  --bg: oklch(0.99 0 0);
  --border: oklch(0.9 0 0);
  --brand: oklch(0.55 0.18 260);
  --danger: oklch(0.55 0.2 25);
  --radius: 0.5rem;
  --space: 0.25rem;               /* base unit; multiply, do not invent */
}
@media (prefers-color-scheme: dark) {
  :root { --fg: oklch(0.95 0 0); --bg: oklch(0.18 0 0); --border: oklch(0.3 0 0); }
}
```

- One primitive set (foreground, background, border, brand, semantic colors) and components reference tokens, not raw values. A second source of color or spacing is a defect.
- Spacing on a single scale from one base unit; a raw `padding: 13px` is a missing token.
- Theme by swapping token values under a selector or media query, not by branching in components. Test every theme for contrast and for images, shadows and borders that assumed light.
- Nested radii: child radius is the parent radius minus the gap between them.
- One accent color. Hover, active and focus states are more prominent than rest, not less.
- Typography: a fluid scale with `clamp()`, relative units (`rem`), line length around 45-75 characters, adequate line height; two font families at most.

## contrast and color

Body text 4.5:1, large text and UI component boundaries 3:1 (WCAG AA). Check computed values in the rendered page, in every theme and state (hover, disabled, placeholder, focus). A brand color is often fine as a fill and fails as small text. Never rely on color alone to carry meaning (errors need an icon or text). Honor `forced-colors` for high-contrast mode where custom styling removes borders.

## layout mechanics

| need | tool |
| --- | --- |
| one axis | flexbox |
| two axes, page frame | grid (named areas for frames) |
| component adapts to its container | container queries |
| intrinsic responsive grids | `grid-template-columns: repeat(auto-fit, minmax(16rem, 1fr))` |
| sticky element | `position: sticky` inside the right scroll container |
| aspect lock | `aspect-ratio` |
| full-height mobile layouts | `dvh` or `svh` units (not `vh`, which ignores browser chrome) |
| right-to-left support | logical properties (`margin-inline`, `padding-block`) |

Mobile first: base styles for narrow screens, enhance upward. Prefer fewer breakpoints and fluid sizing over many.

## preventing overflow

- `min-width: 0` on flex and grid children, or long text forces overflow.
- `flex-wrap` on header and nav rows; width `100%` rather than `100vw` (which includes the scrollbar).
- `overflow-wrap: anywhere` for user-generated text; images and media `max-width: 100%`.
- Wide tables and code scroll inside their own container.
- `overflow-x: clip` on the body is a backstop, not a fix.
- Test with long strings, many items, and zero items.

## interaction

Every interactive element has hover, focus-visible, active and disabled states; the focus ring is never removed without a replacement of equal visibility. Target size: at least 24x24 CSS pixels to meet WCAG 2.2 AA; 44x44 recommended for touch. Motion: short (about 100-250ms) for feedback, animate `transform` and `opacity`, and honor `prefers-reduced-motion`. Do not trap focus except in modals, and return it to the trigger when they close.

## verify in a real browser

A model reading source cannot see layout. Run the built app and audit the rendered page with the tested script in this skill:

```bash
pip install playwright && playwright install chromium     # once
python scripts/page_audit.py http://localhost:3000 --widths 390,768,1024 --shots shots
python scripts/page_audit.py dist/index.html              # a static file also works
python scripts/page_audit.py <url> --dark                 # render with prefers-color-scheme: dark
```

It opens the page in Chromium at each width and reports (exit status 1 when anything is found): horizontal overflow with the offending elements, console errors, cumulative layout shift (against the 0.1 threshold), images without alt text or reserved space, form controls and buttons without an accessible name (a placeholder or an option list is not a name), text contrast computed from rendered colors against the 4.5:1 and 3:1 thresholds, tap targets under 24x24 CSS pixels, keyboard focus indicators that do not change the element's appearance, and a missing `lang`, title or viewport tag. It writes full-page screenshots; open them and look.

What it cannot do: judge hierarchy, spacing or taste, notice that a table scrolls with no visual hint, evaluate meaning (alt text quality, label wording), test screen readers, or measure real-user performance. It skips text over images and gradients (contrast marked unknown). A clean audit means "no known mechanical defects", never "good". Treat it as the floor, add an axe-based scan if the project has one, tab through the page yourself, and test it on a known-bad page before trusting a clean result on a new one (worked-example.md shows why: its own first version missed an unlabeled `select`).

## review

Check 390, 768 and 1024px, light and dark, empty and long-content states, keyboard only, and 200% zoom. Read the screenshot rather than assuming the code produced the layout you imagined.
