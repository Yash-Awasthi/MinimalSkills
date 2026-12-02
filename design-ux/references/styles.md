# styles

Load when choosing or applying a visual direction, or when a design looks generic.

## choose from the product, not from taste

| product | direction | avoid |
| --- | --- | --- |
| developer tool | dense, mono accents, dark default, keyboard-first | illustration-heavy hero |
| finance or analytics dashboard | neutral, tabular numbers, calm accent, clear data hierarchy | gradients behind data |
| consumer app | warm, generous type, one confident accent | dense tables |
| editorial or content | serif or characterful display type, long measure, rules | card grids everywhere |
| internal admin | utility first, high density, predictable patterns | brand expression over speed |
| marketplace | photo-led, neutral chrome | strong brand color behind product images |
| onboarding | one idea per screen, large type, clear next step | dense forms, competing calls to action |
| health, safety, kids | clarity, large targets, calm color, plain language | clever, low-contrast, small targets |

## families (starting points, not recipes)

| family | markers | risk |
| --- | --- | --- |
| swiss / international | grid, sans, flush-left, one accent, generous white | bland without excellent type |
| editorial | serif display, rules, strong scale contrast | slow to scan in dense UI |
| brutalist / neo-brutalist | raw borders, mono or heavy type, hard shadows, saturated color | tiring at density |
| glass | blur, translucency, layered depth | contrast and legibility failures |
| soft or neumorphic | low-contrast soft shadows | invisible controls |
| terminal | mono, limited palette, dark | accessibility, long reading |
| material | elevation, motion, ripple, systematic components | generic feel unless customized |
| playful or illustrated | hand-drawn shapes, bright color, character | clutter, inconsistent illustration quality |

A family is a set of constraints. Fix the type pair, palette, radius, border and shadow rules, motion character and density as tokens before the first component. Apply them to UI, illustration, icons and empty states, or the result reads as unfinished.

## making it specific

Generic output has recognizable tells: purple-to-blue gradients, a default system or stock sans for everything, identical rounded cards in a grid, centered hero with two buttons, stock emoji icons, gray-on-gray text, and lorem ipsum. To avoid them:

- Choose a typeface pairing with character that suits the product (a display face for headlines, a workhorse for UI). Verify licenses and loading cost.
- Use a restrained palette with one decisive accent and a deliberate neutral temperature (warm or cool), not a rainbow.
- Give the layout a point of view: asymmetric composition, scale contrast, a strong grid, or a bold use of whitespace; not every section needs a card.
- Use real content and real data shapes; design for the longest label and the empty state.
- Add one memorable detail that belongs to the product (a data visualization style, a motion signature, a distinctive component), not decoration.
- Check the result against the question: could this page belong to any product? If yes, it is not finished.

Restraint is also a choice: a plain, fast, well-aligned interface in a utility product is the correct design; novelty must serve the task.

## type, color and composition rules of thumb

- Hierarchy through size first, then weight, then color, then position. Three levels of emphasis maximum.
- One focal point per viewport; two competing primary calls to action split attention.
- Body 16px or larger; measure 45-75 characters; a full-width paragraph on a wide screen is unreadable.
- Text over a photo needs a scrim measured at its worst point.
- Group with proximity; align edges; keep one spacing rhythm. Break the pattern once, on purpose.
- Icons from one family at one stroke weight; labels on icons whose meaning is not universal.

## anti-patterns

gradient on every card; three accent colors; centered body text past two lines; icon sets mixed from different families; shadows on flat surfaces; decorative animation on load; placeholder copy in a delivered design; a hero that pushes the product below the fold on a laptop; text baked into images; low-contrast muted text used for important information.
