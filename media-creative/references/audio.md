# audio

Load for loudness, mixing, voice, and audio delivery. Measure rather than guess; listen on phone speakers and headphones.

## loudness targets

Targets depend on the platform and format. Common starting points (confirm current platform specs):

| use | integrated loudness | true peak |
| --- | --- | --- |
| web video and streaming music | around -14 LUFS | at most -1 dBTP |
| podcasts and spoken word | around -16 LUFS (stereo) | at most -1 dBTP |
| broadcast (EBU R128) | -23 LUFS | at most -1 dBTP |

Platforms differ in what normalization does, so check the one you deliver to. Spotify's guidance for artists is -14 LUFS integrated with a true peak below -1 dB (below -2 dB if the master is louder than -14), and it can also raise quiet tracks, within true-peak limits; YouTube and Tidal are reported to turn loud audio down only; Apple's podcast guidance is about -16 LKFS (plus or minus 1 dB) with a true peak at or below -1 dBFS; EBU R128 broadcast is -23 LUFS with a true peak at or below -1 dBTP. These targets and tolerances are published by the platforms and change, so confirm the current ones. Preserve dynamics: heavy limiting to be loud sounds worse after the platform normalizes.

## measure

```bash
ffmpeg -i in.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -15      # integrated loudness, loudness range, true peak
```

Report integrated loudness (LUFS), loudness range (LU) and true peak (dBTP).

## normalize accurately

`loudnorm` has two modes. Single-pass adjusts dynamically and can reshape the loudness range. Two-pass measures first and then applies a fixed gain (`linear=true`) when the true-peak limit allows, which preserves the original dynamics; if the gain would exceed the true-peak ceiling, it falls back to dynamic processing. **Neither is reliably closer to the target.** Measured on two signals (target -16 LUFS, independent `ebur128` meter): on an 8 s signal single-pass landed at -15.9 and two-pass at -15.6; on a 12 s signal with a much wider dynamic range single-pass landed at -16.6 and two-pass at -16.0. `loudnorm` also reads the input slightly differently from the independent meter (-22.38 against -22.0 on the first signal), which is where the offsets come from. So: use two-pass when you want to keep the dynamics, accept a tolerance (Apple's podcast guidance is plus or minus 1 dB), and **verify the delivered file with an independent meter**.

```bash
ffmpeg -i in.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2> measure.txt
# then apply: loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=...:measured_TP=...:measured_LRA=...:measured_thresh=...:offset=...:linear=true
```

Re-measure after normalization and after any encode: lossy encoding changes both numbers. In the measured example, audio normalized to -16.0 LUFS and a true peak of -1.6 measured -16.3 LUFS and -1.8 dBFS after the AAC encode, and a deliberately hot mix (+8 dB) came out of the encoder at a true peak of +2.0 dBFS (clipped). Leave headroom (a true-peak ceiling around -1 to -1.5 dBTP before encoding) and run `scripts/media_check.py` on the delivered file.

## voice and music mix

- Clean and level the voice first (remove noise and clicks, gentle compression, de-ess if needed), then bring in music.
- Duck music under speech with sidechain compression rather than a static volume cut, so the bed stays audible in pauses and out of the way during speech.

```bash
ffmpeg -i music.mp3 -i voice.wav -filter_complex \
 "[1:a]asplit=2[v1][v2];[0:a][v2]sidechaincompress=threshold=0.05:ratio=8[m];[m][v1]amix=inputs=2:duration=longest" mix.wav
```

- Check the mix on phone speakers, earbuds and a laptop; consonants should stay intelligible. Music should sit roughly 8-12 dB under speech during talking, as a starting point to tune by ear.
- Match sample rates (48 kHz is standard for video, 44.1 kHz for music-only) and avoid unnecessary resampling.

## formats

| need | format |
| --- | --- |
| editing and masters | WAV or FLAC, 48 kHz (or source rate), 24-bit |
| web and podcast delivery | AAC (M4A) or MP3 at a sensible bitrate (about 96-128 kbps for speech); Opus where supported |
| video | AAC in MP4, 128-192 kbps stereo |
| transcript or captions | text alongside (SRT, WebVTT, plain transcript) |

Keep the lossless master; encode once from it.

## synthesized speech and voice

Do not clone or imitate a real person's voice without their explicit consent, and do not use synthetic voices to deceive. Label synthetic narration where appropriate. Review generated speech for mispronounced names, numbers, acronyms and prosody; use phonetic spelling or markup supported by the tool for corrections. Keep the script as the source of truth so audio can be regenerated.

## music and sound effects

Use licensed, original or properly cleared audio; record the licence and its limits (territory, term, commercial use, attribution). Sampling or imitating recognizable copyrighted music is a rights problem, not a style choice. Keep stems separate where possible so mixes can be revised.

## accessibility

Provide captions and transcripts for speech; provide audio description when visuals carry meaning that is not narrated; avoid autoplay with sound; offer volume and mute controls; keep sudden loud sounds out of the mix.

## review

Measured loudness and true peak recorded; checked on phone speakers and headphones; no clipping or noise; speech intelligible over music; licences and consent recorded; masters kept.

## sources

- Spotify for Artists, "Loudness normalization" (-14 integrated LUFS; true peak below -1 dB, below -2 dB for louder masters; raises quiet tracks within true-peak limits); Apple's podcast loudness guidance as reported by WBUR (about -16 LKFS plus or minus 1 dB, true peak at or below -1 dBFS); EBU R128 (-23 LUFS, true peak at or below -1 dBTP); Auphonic's loudness-target summary (YouTube and Tidal normalize downward only).
- The loudnorm measurements above were run here with ffmpeg 6.1.1 and its `ebur128` filter on synthetic pink-noise signals; a speech recording may differ.
