# design-system

Load for tokens, type, spacing, color, motion, states and contrast.

## token layers

| layer | example | rule |
| --- | --- | --- |
| primitive | `--gray-900` | raw value, never used in a component |
| semantic | `--fg`, `--bg`, `--border`, `--accent` | what components use |
| component | `--card-bg` | only when a semantic token is not enough |

Two layers cover most products. Components read semantic tokens and never contain a hex value. Name roles, not values (`--danger`, not `--red`). Export tokens from one source to CSS variables and to the design tool; a rename in one place and not the other drifts within a week.

## color

Roles: background, surface, border, text, muted text, accent, and semantic danger, success, warning, info. About a dozen tokens per theme is plenty.

- One accent in use at a time; the neutral scale carries most of the interface.
- Prefer a perceptual space such as OKLCH to build ramps so equal steps look equal.
- Never encode state in hue alone; add an icon, label or weight.
- Dark mode is a second designed palette: near-black and off-white rather than pure black on pure white, reduced saturation, and re-checked contrast, elevation and borders.
- Brand colors often pass as fills and fail as small text.

## contrast

```js
const lin = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
const lum = ([r, g, b]) => 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
const ratio = (a, b) => { const [hi, lo] = [lum(a), lum(b)].sort((x, y) => y - x); return (hi + 0.05) / (lo + 0.05); };
```

WCAG 2.x AA: 4.5:1 for body text, 3:1 for large text (about 24px, or 19px bold) and for UI component boundaries and meaningful graphics. Placeholder text is text. Disabled controls are exempt but must remain distinguishable. Measure computed colors in the rendered page, in each theme and state, including text over images (add a scrim and measure the worst case). Newer contrast models (APCA) are useful for judgment but WCAG 2.x remains the compliance standard. `scripts/design_gate.py` checks a token file for these ratios per theme, for a consistent type-scale ratio and for an on-grid spacing scale; it exited 1 on both a generic palette and on my own first scale. Text over a gradient or image is not covered by simple tools (the frontend-ui audit skips it): compute the worst case, for example white at 80% opacity over a purple-to-blue gradient measured 3.29:1 at the purple end and 2.92:1 at the blue end, both below 4.5:1.

## type

- One family for UI, optionally one for display. Two weights per family cover most needs; a third is emphasis the layout should have carried.
- Scale ratio: about 1.2 for dense product UI, 1.25 for marketing, 1.333 for editorial. A step far from the median ratio (in a measured case 39 to 61 against a 1.25 median) reads as accidental; either add the missing steps (adding 49 fixed it) or document the display jump on purpose. Many sizes that are not on a scale means the scale is decorative.
- Body 16px or larger on the web (18px for long reading); line height around 1.5 for body and 1.1-1.25 for display; measure 45-75 characters.
- Tabular figures (`font-variant-numeric: tabular-nums`) in any column of numbers.
- Use relative units so text scales with user settings; test at 200% zoom.
- Load fonts without shifting layout: self-host, subset, preload what is above the fold, and match fallback metrics.

## spacing and layout

One base unit (4px or 8px) and a short scale (4, 8, 12, 16, 24, 32, 48, 64). Whitespace groups; borders separate only when grouping fails. Use a consistent rhythm: one gap between sections and one inside them. Align to a grid; break it deliberately, once, for emphasis. Create density on purpose: data tools tolerate tight spacing, marketing needs air.

## radius and elevation

One radius family. Nested corners: child radius equals parent radius minus the gap between them. Elevation from one shadow scale of about three levels; do not stack a border and a shadow on the same surface without a reason; flat surfaces need no shadow.

## motion

| use | typical duration |
| --- | --- |
| hover and press feedback | 100-150ms |
| elements entering or leaving | 150-250ms |
| layout changes | 200-300ms |
| anything the user repeats constantly | none or minimal |

Ease out on entry, ease in on exit; animate `transform` and `opacity`. Motion explains spatial or causal change; it does not decorate. Honor `prefers-reduced-motion` by replacing movement with a fade or nothing.

## states

Every interactive component: default, hover, focus-visible, active, disabled, loading, error. Every data view: loading, empty, error, partial, success, and long or missing content. A component missing a state is incomplete, and the missing state is where bugs live.

## accessibility floor

A visible keyboard focus indicator (AA, 2.4.7), not hidden behind sticky headers or banners (AA, 2.4.11 Focus Not Obscured), with at least 3:1 against the unfocused state as the practical bar (the formal focused-versus-unfocused measure is 2.4.13, which is AAA); target size at least 24x24 CSS pixels (2.5.8, AA) unless an exception applies (enough spacing around a smaller target, an equivalent control elsewhere, an inline link in a sentence, or an essential size), with 44x44 recommended for touch; keyboard operable with logical order; labels for inputs; alt text or decorative marking for images; sufficient contrast; no reliance on color alone; no content that flashes; captions and transcripts for media; support for text resizing and reflow at 320px width.

## documentation

Keep one page that documents the scale and rules, plus living examples. A gallery listing every token value goes stale each release; prefer documenting the decision rules.

## sources

- W3C WCAG 2.2 and the Understanding documents: 2.5.8 Target Size (Minimum) at AA (24 by 24 CSS pixels with spacing, equivalent, inline and essential exceptions); 2.4.11 Focus Not Obscured (Minimum) at AA; 2.4.7 Focus Visible at AA; 1.4.11 Non-text Contrast (3:1) at AA; 2.4.13 Focus Appearance (3:1 focused versus unfocused) at AAA.
