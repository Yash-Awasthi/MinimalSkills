# worked example: media defects you cannot see in the source, measured

Load when you transcode, trim, normalize or deliver video and audio, or want evidence for the rules in SKILL.md. Everything below was run with ffmpeg and ffprobe 6.1.1 (Ubuntu build) on synthetic sources (`testsrc2` video, pink-noise audio), so there are no rights questions and every number is reproducible with the commands shown. Honest limits: synthetic noise is not speech or music, no real player or phone was used (so "players that refuse X" is reported behavior, not something tested here), and one expected result could not be reproduced (see D).

## A. variable frame rate hides behind `r_frame_rate`

```bash
ffmpeg -y -f lavfi -i "testsrc2=size=640x360:rate=30:duration=8" -vf "select='not(eq(mod(n,3),1))'" -fps_mode vfr -c:v libx264 -pix_fmt yuv420p vfr.mp4
ffmpeg -y -i vfr.mp4 -fps_mode cfr -r 30 -c:v libx264 -pix_fmt yuv420p cfr.mp4
```

```
VFR file:  r_frame_rate=30/1  avg_frame_rate=20/1  nb_frames=160   frame intervals: 79 x 33 ms, 80 x 67 ms
after cfr: r_frame_rate=30/1  avg_frame_rate=30/1  nb_frames=240   frame intervals: 239 x 33 ms
```

`r_frame_rate` says 30 for a file that averages 20 frames per second. Compare it with `avg_frame_rate` and look at the interval histogram; converting to constant frame rate duplicated frames (160 to 240) and made every interval equal.

## B. an RGB source becomes a 4:4:4 profile unless you ask for 4:2:0

```
libx264, no -pix_fmt:       High 4:4:4 Predictive, yuv444p
libx264, -pix_fmt yuv420p:  High, yuv420p
```

The first is a valid file that many players and hardware decoders are reported not to play. The cure costs nothing: always state the pixel format for delivery files.

## C. untagged color is a guess the player makes

```
untagged: color_space=unknown  color_primaries=unknown  color_transfer=unknown
tagged:   color_space=bt709    color_primaries=bt709    color_transfer=bt709
```

## D. `faststart`: the expected failure did not reproduce, and that is the finding

The documented default for the MP4 muxer's `movflags` is 0, yet a plain encode in this build already put the index first:

```
no flag:       ftyp@0 -> moov@32 -> free@2170 -> mdat@2178
+faststart:    ftyp@0 -> moov@32 -> free@2170 -> mdat@2178     (byte-identical layout and size: 398,809 bytes)
```

I could not explain this from the flags, so I make no claim about why. The lesson is about method: do not assume a default (here it differed from what I expected), set `-movflags +faststart` explicitly, and **check the box order of the delivered file**. `scripts/media_check.py` does that, and because this ffmpeg would not produce a moov-last file, the checker's box-order logic is tested on synthetic byte sequences (moov first, moov last, no moov, a 64-bit box size).

## E. trimming with `-c copy` (a keyframe every 2 s, cut at 1.0 s for 3 s)

```
-ss 1.0 -c copy:  122 frames, duration 3.134 s, first packet at pts -1.0 s flagged D (discard)
re-encode:         90 frames, duration 3.000 s, first packet at pts  0.0 s, a keyframe
```

Stream copy starts at the previous keyframe and hides the lead-in with an edit list; a player that honors the list starts at the cut, a tool or player that ignores it shows an extra second. Re-encode when the exact start, length or frame count matters.

## F. loudness: normalizing is not the same as meeting the target

Target -16 LUFS, true peak -1.5, measured with an independent `ebur128` meter (not `loudnorm`'s own):

```
signal 1 (8 s, moderate dynamics):   raw -22.0   single-pass -15.9 (LRA 3.8 -> 4.3)   two-pass -15.6 (LRA 3.8)
signal 2 (12 s, wide dynamics):      raw -20.1   single-pass -16.6 (LRA 9.6 -> 9.2)   two-pass -16.0 (LRA 9.2)
loudnorm's own pass-1 reading of signal 1: -22.38 against -22.0 from the independent meter
after AAC encoding of the two-pass result: -16.3 LUFS, true peak -1.8 dBFS (before: -16.0, -1.6)
a deliberately hot mix (+8 dB): -12.6 LUFS after encoding, true peak +2.0 dBFS (clipped)
```

What this says. Single-pass was closer on one signal and two-pass on the other, so neither is reliably more accurate; two-pass's value is that it applies a fixed gain and keeps the original dynamics (signal 1's range stayed at 3.8 LU) when the true-peak limit allows. `loudnorm` measures slightly differently from another meter, which explains offsets of a few tenths of a LU. Encoding moves the numbers again. So: normalize with headroom, then **measure the delivered file** with a meter that is independent of the one you used to normalize, against the platform's published tolerance.

## the checker on a bad file and a good file

```bash
# bad: variable frame rate, RGB source (4:4:4), untagged color, hot audio
ffmpeg -y -f lavfi -i "testsrc2=size=640x360:rate=30:duration=12" -i raw2.wav -af volume=8dB \
  -vf "select='not(eq(mod(n,3),1))',format=rgb24" -fps_mode vfr -c:v libx264 -c:a aac -b:a 128k -ar 48000 -shortest bad.mp4
# good: constant rate, 4:2:0, tagged, faststart, two-pass-normalized audio
ffmpeg -y -f lavfi -i "testsrc2=size=640x360:rate=30:duration=12" -i two2.wav -vf "fps=30,format=yuv420p" -fps_mode cfr \
  -c:v libx264 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 128k -ar 48000 -movflags +faststart -shortest good.mp4
```

```
bad.mp4   FAIL pixel format       yuv444p (High 4:4:4 Predictive)   want yuv420p
          FAIL color tags         None/None/None                    want bt709
          FAIL frame rate         avg 20.00                         want 30
          FAIL constant frame rate  r_frame_rate 30.00 vs avg 20.00   want equal
          FAIL integrated loudness -12.6 LUFS                       want -16 +/- 1.0
          FAIL true peak          2.0 dBFS                          want <= -1.0
          6 failure(s)   [exit 1]
good.mp4  14 checks pass       -16.3 LUFS, -1.8 dBFS, bt709/bt709/bt709, avg 30.00 = r_frame_rate 30.00   [exit 0]
7 tests, all pass
```

Six planted defects, six failures, nothing else flagged, and the good file passes everything including the loudness shift that encoding introduced. (Same rule as the frontend and research skills: a checker that has only said "pass" proves nothing, so it was run on a known-bad file.)

## what to take from it

| habit | evidence |
| --- | --- |
| compare `avg_frame_rate` with `r_frame_rate`, and look at intervals | 30 declared, 20 real |
| always set the pixel format | RGB in, 4:4:4 out |
| tag color explicitly | unknown became bt709 |
| set `faststart` explicitly and check the box order | the default surprised me |
| re-encode when exactness matters | 122 frames instead of 90 |
| normalize with headroom, then measure the delivered file independently | -16.0 became -16.3; +8 dB clipped to +2.0 |

## not covered

Real speech and music, perceptual quality (CRF choices, banding, artifacts), captions and accessibility, color-managed HDR, audio sync after long edits, and anything about generated media or rights, which are covered in SKILL.md and the images reference. A passing spec check says the file meets its stated technical delivery requirements, not that it is good.
