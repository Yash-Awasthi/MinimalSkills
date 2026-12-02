# video

Load for ffmpeg work, programmatic video, captions, delivery and verification.

## probe before you work

```bash
ffprobe -v error -show_entries stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,pix_fmt,color_space,sample_rate,channels:format=duration,size,bit_rate -of default=nw=1 in.mp4
```

Check dimensions, frame rate (and whether it is constant), pixel format, colorspace, audio sample rate and duration. Screen recordings and phone footage are often **variable frame rate**, and `r_frame_rate` can hide it: in a measured clip with every third frame dropped, `ffprobe` reported `r_frame_rate=30/1` but `avg_frame_rate=20/1` (160 frames in 8 s, frame intervals of 33 ms and 67 ms), and after `-fps_mode cfr -r 30` it reported 30/1 and 30/1 with 240 frames and a single 33 ms interval. Compare the two numbers, and check frame intervals when sync matters; convert to a constant rate before editing or the result stutters and audio drifts:

```bash
ffmpeg -i in.mp4 -r 30 -fps_mode cfr -c:v libx264 -crf 18 -c:a aac cfr.mp4   # older builds use -vsync cfr
```

## common ffmpeg tasks

| task | command |
| --- | --- |
| transcode for web | `ffmpeg -i in.mp4 -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart out.mp4` |
| scale, keep aspect | `-vf "scale=1920:-2"` (the `-2` keeps an even height) |
| fast trim, no re-encode | `ffmpeg -ss 00:00:12 -i in.mp4 -t 18 -c copy out.mp4` (cuts on keyframes; measured below) |
| frame-accurate trim | put `-ss`/`-to` after `-i` and re-encode |
| extract frames | `ffmpeg -i in.mp4 -vf fps=1 frames/%04d.png` |
| contact sheet | `ffmpeg -i in.mp4 -vf "fps=1/10,scale=320:-1,tile=4x4" sheet.png` |
| scene changes | `-vf "select='gt(scene,0.3)'"` with `-vsync vfr` and frame output |
| concatenate identical encodes | `ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4` |
| burn subtitles | `-vf "subtitles=captions.srt"` |
| extract audio | `ffmpeg -i in.mp4 -vn -c:a copy out.m4a` |

- `-pix_fmt yuv420p` is needed for broad playback compatibility (browsers, QuickTime, phones) when the source is another pixel format. Measured: an RGB source encoded with `libx264` and no `-pix_fmt` came out as `High 4:4:4 Predictive` (`yuv444p`), a profile many players and hardware decoders do not support; with `-pix_fmt yuv420p` it was `High` (`yuv420p`).
- Tag colorspace for HD content (`-colorspace bt709 -color_primaries bt709 -color_trc bt709`) so colors do not shift between players. Measured: an untagged encode reports `unknown` for color space, primaries and transfer; the tagged one reports `bt709` for all three, so the player no longer has to guess.
- `-crf` roughly 18-23 for H.264 delivery (lower is higher quality and larger); pick by viewing, not by rule. Use `-preset` slower for smaller files when time allows.
- `-movflags +faststart` moves metadata (the `moov` box) to the front so web playback can start before the whole file downloads. Set it explicitly and verify the layout instead of assuming: in the ffmpeg 6.1.1 build used for this skill the default output already had `moov` before `mdat` (the layout `+faststart` produces) even though the muxer's documented default flags are 0, so the failure could not be reproduced there, but other encoders, editors and screen recorders do export `moov` last. `scripts/media_check.py` scans the top-level boxes and its box-order logic is tested on synthetic byte sequences.
- Never re-encode repeatedly; derive every output from the master.
- Codecs and containers differ in support: H.264 and AAC in MP4 are the safest; check AV1, HEVC and VP9 support for your audience.

## programmatic video (Remotion and similar)

Code-driven renderers draw each frame as a pure function of the frame number.

```tsx
const frame = useCurrentFrame();
const { fps, durationInFrames } = useVideoConfig();
const opacity = interpolate(frame, [0, 15], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
return <AbsoluteFill style={{ opacity }}><Title text={title} /></AbsoluteFill>;
```

- The frame number is the only clock. No `Date.now()`, unseeded `Math.random()`, wall-clock timers or network reads inside a frame; pass data in as props and seed randomness. A render that differs between two runs is a defect.
- Fix fps and duration in frames; compute from `useVideoConfig()`. Verify frame count equals duration x fps after rendering.
- Clamp `interpolate` outputs at the edges or values overshoot.
- Preload fonts, images and data before rendering the frame that needs them, or frames render without them.
- Audio: one track element per source, volume as a function of frame, no clipping.
- Render on a machine or container with a pinned browser and fonts (CI), not a developer laptop, so output is reproducible. Split long renders into segments and concatenate so a failure costs one segment.
- Check the current licence terms of the renderer before commercial use. Remotion, for example, is free for individuals and for organizations of up to 3 people (counted across the whole company, not only the people who use it), and otherwise needs a Company License with per-seat or per-render pricing; the terms were changing with Remotion 5.0, so read the current page.
- Other timeline-from-data tools follow the same rule: the scene reads only its inputs.

## generated video

Generated clips are short and can be inconsistent across shots. Plan with a shot list, keep reference frames and a style description for continuity, generate shots separately, and edit them together with consistent color, frame rate and audio. Check each clip at full size for temporal artifacts (morphing, flicker, hands, text), keep audio separate and designed deliberately, and label synthetic footage. Do not generate or alter footage to depict real people or events deceptively.

## delivery

| slot | typical spec | notes |
| --- | --- | --- |
| web, 16:9 | 1920x1080, H.264/AAC MP4, bitrate to the size cap | poster image and captions track |
| vertical short, 9:16 | 1080x1920 | keep key content out of the top and bottom interface zones; check each platform's current safe-area guidance |
| square feed, 1:1 | 1080x1080 | crop from the master, not a re-render |
| thumbnail | 1280x720 | text legible at about 320px wide; under the platform's file cap |

Confirm current platform limits (duration, file size, resolution, codec) before delivery; they change.

## captions and transcripts

- Generate with a speech model, then read every line against the audio: names, numbers, jargon and homophones are the usual errors.
- Typical readability limits: two lines, about 42 characters per line, roughly 1-6 seconds per cue, reading speed comfortable for the audience.
- Sidecar formats (SRT, WebVTT) for players that support them; burned-in captions for platforms that need them. Provide a full transcript where useful.
- Describe important non-speech sounds; provide audio description or a text alternative when visual content carries meaning that is not narrated.

## accessibility and safety

No content that flashes more than three times per second; respect reduced-motion and autoplay preferences; maintain contrast of on-screen text; keep controls and captions usable on mobile.

## verify

1. `ffprobe` the output against the spec (size, fps, duration, codecs, pixel format, audio).
2. Measure loudness and peaks (audio.md).
3. Extract a contact sheet and a few full-size frames; watch the whole thing once at normal speed with sound, and on a phone.
4. Confirm captions line up with speech.
5. Confirm file size and that playback starts promptly (`faststart`).
6. Commit the render command, inputs and versions so it can be reproduced.

## trimming with -c copy: what it costs (measured)

A 10 s clip with a keyframe every 2 s, cut at 1.0 s for 3 s:

| method | frames | duration | first packet |
| --- | --- | --- | --- |
| `-ss 1.0 -c copy` | **122** (expected 90) | 3.134 s | the previous keyframe at pts -1.0 s, flagged `D` (discard) through an edit list |
| re-encode | 90 | 3.000 s | a keyframe at 0.0 |

Stream copy starts at the keyframe before the cut and relies on an edit list to hide the lead-in; players that honor it start at the cut, but editors, concatenation tools and some players show or mis-handle the extra second. Re-encode (or cut on a keyframe) when the exact start, duration or frame count matters, and verify with `ffprobe`.

## sources

- Remotion license pages and FAQ (free for individuals and organizations of up to 3 people; Company License otherwise; Remotion 5.0 terms in transition).
- All other figures on this page were measured with ffmpeg and ffprobe 6.1.1 on synthetic test sources (worked-example.md).
