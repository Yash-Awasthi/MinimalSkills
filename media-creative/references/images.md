# images

Load for image generation, editing, crops, thumbnails, covers, delivery and accessibility.

## prompt

```
subject:      what, doing what
setting:      where, time of day, weather
light:        direction, quality, color temperature
camera:       lens (wide, normal, macro), depth of field, angle
palette:      a few colors, contrast level
composition:  framing, negative space reserved for type or UI
style:        medium or reference vocabulary, avoiding living artists' names and trademarks
```

Write it as one coherent paragraph, concrete and specific. Say what to exclude when the tool supports negatives. Specify the aspect ratio the tool supports natively; a native ratio beats cropping a square. For consistency across a set, reuse the same style description, palette and (where supported) seeds or reference images.

## provider behavior

Models and APIs change quickly, so read the current documentation for the tool in use: supported sizes and aspect ratios, parameter names, rate limits, pricing, content policies, whether results are returned as base64 or as expiring URLs, and licence terms for outputs.

| behavior | consequence |
| --- | --- |
| lettering inside images | unreliable; set type in code |
| hands, teeth, reflections, symmetry, small faces, repeated objects | inspect at delivery size and at 100% |
| unsupported size or aspect | rejected or resized unpredictably; request supported sizes |
| seed and settings | store them with the asset or the next render differs |
| multiple images per call | multiplies cost; generate one, judge, then iterate |
| temporary URLs | download and store the file immediately |
| policy refusal | rewrite the subject; do not retry the same prompt or try to evade the policy |
| upscaling | one pass from the master; chained upscales amplify artifacts |

## iterate

Change one thing per pass (prompt, then seed, then size or strength) so results stay attributable. For edits, change one attribute at a time ("make it darker and remove the chair" usually does both badly), keep the original, use inpainting for small regions and a fresh generation for layout changes. Check how much an image-to-image strength setting preserves composition before relying on it. Evaluate candidates at the final size, side by side.

## stills for products and real subjects

A generated depiction of a real product must match the real product's proportions, features and branding; otherwise it misleads. Prefer real photography for product claims. If you must composite, retain a record of what is synthetic. Do not generate images of real people, private individuals or identifiable minors; do not produce deceptive depictions of events.

## delivery

| slot | typical size | format |
| --- | --- | --- |
| web hero | about 1600-2400 px wide | AVIF with WebP fallback |
| card or tile | about 800 px wide | WebP |
| avatar | 512x512 or smaller | WebP, square crop with a safe face area |
| social share (Open Graph) | 1200x630 | PNG or JPEG; check the platform's current guidance |
| video thumbnail | 1280x720 | JPEG or WebP, under the platform's size cap |

- Export at about 2x the displayed CSS size for high-density screens and cap the long edge.
- Use sRGB for web unless a wide-gamut workflow is deliberate; embed or tag the profile.
- Compare file size at the chosen quality, not the default; strip unneeded metadata (and remove location data from photos intended for publication).
- Keep a lossless or high-quality master; derive each slot from it.
- Cover art and thumbnails are judged at small sizes (for example 200px wide): a detail that reads only at full size is lost.

```bash
ffmpeg -i master.png -vf "scale=1600:-2" -quality 82 hero.webp     # example; use the tool and settings your project standardizes on
```

## accessibility

- Alt text describes function or meaning in context ("invoice total panel showing a late fee"), not pixels ("blue rectangle"); decorative images get empty alt text.
- Text over images needs contrast of at least 4.5:1 (3:1 for large text) at the worst part of the image, not the average; use a scrim or solid backing rather than hoping.
- Do not bake essential text into images without a text equivalent.
- Avoid autoplay loops longer than a few seconds without a pause control; respect reduced-motion preferences; no rapid flashing.

## provenance and rights

Record with each asset: source, licence (and its limits), prompt, tool and model version, seed, date, and edits. This enables regeneration, audit and takedown handling. Check the licence of any input image or font, and the terms of the generation tool for commercial use. Consider embedding content credentials or provenance metadata where the workflow supports it. Disclose synthetic imagery where required by the platform, the client or the law.

## review

View at the delivery size and on a phone; check edges, hands, text, repeated elements and brand correctness; check contrast; confirm file size and format; confirm licences recorded.
