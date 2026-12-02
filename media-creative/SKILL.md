---
name: media-creative
description: "Produce and deliver images, video and audio: generation prompts and iteration for stills, editing and cropping, thumbnails and covers, programmatic video (Remotion and similar code-driven renderers), ffmpeg trimming and transcoding, captions, loudness and audio mixing, delivery specs, accessibility, rights and provenance. Use when the task creates, edits, converts, checks or delivers media assets. Not for UI visual systems (design-ux) or written copy (writing-docs)."
---

# media-creative

Media work fails in boring, expensive ways: the wrong size for the slot, a licence nobody checked, text rendered by a generator that is misspelled, a video that stutters because of variable frame rate, audio too quiet on a phone, a render nobody can reproduce. Decide the delivery spec first, keep the recipe, and check the output at the size and on the device where it will be seen.

## route

- still images: generation, editing, crops, thumbnails, covers, delivery, accessibility -> references/images.md
- video: ffmpeg, programmatic renders, captions, delivery, verification -> references/video.md
- audio: loudness, mixing, voice, formats -> references/audio.md
- measured ffmpeg experiments (variable frame rate, pixel format, color tags, trimming, loudness) and a spec checker -> references/worked-example.md
- the delivery-spec checker -> scripts/media_check.py
- how to test this skill itself -> evals/README.md

## rules that matter

1. **Priority: rights, then delivery spec, then accessibility, then style.** An asset you cannot legally ship blocks the render.
2. **Fix the delivery spec before choosing a tool**: pixel size and aspect, format and codec, duration, frame rate, file size cap, loudness target, safe areas, accessibility needs.
3. **Rights and consent are part of the brief.** Record the licence and source of every input asset (stock, music, fonts, footage, models). Do not use copyrighted characters, trademarks or trade dress you have no right to. Do not generate the likeness or voice of a real person without their consent, and do not imitate a living person to mislead. Ask for a licensed or original asset when rights are missing.
4. **Label synthetic media honestly.** Generated or stock imagery and audio is never presented as a documentary capture. Attach provenance (tool, model version, prompt, date) and, where required or appropriate, disclosure or content credentials.
5. **Prompt for the frame, not the idea.** Subject, action, setting, light, lens or camera, palette, composition and the safe area for overlays. A list of adjectives produces a generic image.
6. **Never trust generated text inside an image.** Set type in code or layout software over the asset; generators still misspell and distort lettering.
7. **Keep the master and the recipe.** Store the source assets, the prompts and seeds, and the exact render commands or scripts. A result without a recipe cannot be revised, audited or reproduced.
8. **Derive, do not re-render.** Make crops and variants from one master at the delivery size; avoid chains of lossy re-encodes and chained upscales.
9. **Judge at the delivery size and device.** Thumbnails at 200px wide, video on a phone, audio on phone speakers and headphones. 100% zoom on a monitor hides the problems.
10. **Accessibility is delivery.** Captions or transcripts for speech, descriptive alt text, sufficient contrast for text over media, no flashing content, user control over autoplay and motion.
11. **Verify with tools, then look, on the delivered file.** Run `scripts/media_check.py` against the spec (size, codec, pixel format, color tags, frame rate and constancy, duration, container layout, audio, loudness and true peak), then watch and listen yourself. Measure after the final encode: in tested runs a file normalized to -16.0 LUFS measured -16.3 after AAC encoding, `r_frame_rate` said 30 for a file averaging 20 fps, and an RGB source encoded by default became a 4:4:4 profile many players reject.

## working loop

1. **Spec**: slot, sizes, formats, duration, loudness, accessibility, rights, deadline, review owner.
2. **Source and license**: gather or generate inputs; record licences and provenance.
3. **Create** at or above the delivery resolution, one variable per iteration (prompt, then seed, then size), keeping the seed and settings.
4. **Assemble** programmatically where timing or data matters; manually only for one-offs.
5. **Export** with the delivery settings; derive variants from the master.
6. **Verify**: probe the file against the spec, check loudness and peaks, view frames and listen, test captions and playback on a real device or player.
7. **Report**: assets with dimensions, format, size, duration and loudness; the recipe; rights notes; what was not reviewed.

## decide

| situation | do |
| --- | --- |
| text must appear in the image | render type in code over a text-free asset |
| one master, many slots | crop or resize per slot from the master; no re-generation |
| exact timing, data-driven or repeatable video | programmatic render, not a manual edit |
| web asset over its size budget | recompress, cap the long edge, use a modern format |
| speech in video or audio | captions or a transcript; normalize loudness; check on phone speakers |
| screen recording with variable frame rate | convert to constant frame rate before editing |
| generator output has artifacts (hands, edges, repeated faces, symmetry) | inspect at delivery size; regenerate or retouch the region |
| source asset licence unknown | do not ship it; ask for a licensed one |
| request to imitate a real person's face or voice | decline unless the person has consented |
| brand kit missing | ask for the kit (colors, fonts, logos, tone) |
| commercial use of a tool or library | read its current licence terms first |

## done means

- `scripts/media_check.py` passes on the delivered file: exact pixel dimensions, codec, pixel format, color tags, constant frame rate, duration and file size match the spec (probed, not assumed)
- loudness and true peak measured against the target; captions present and checked for names and numbers
- safe areas clear of platform interface elements; text contrast measured at the worst point
- licences and provenance recorded; synthetic media labelled
- the render is reproducible from the repository (recipe committed)
- what was not reviewed at delivery size or on-device is stated
