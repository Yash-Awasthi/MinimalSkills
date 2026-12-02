#!/bin/bash
# prints "I=<LUFS> LRA=<LU> TP=<dBFS>" for any media file
ffmpeg -nostats -hide_banner -i "$1" -af ebur128=peak=true -f null - 2>&1 | awk '/Summary:/{s=1} s&&/^ *I:/{I=$2} s&&/LRA:/&&!/LRA (low|high)/{L=$2} s&&/Peak:/{P=$2} END{printf "I=%s LRA=%s TP=%s\n", I, L, P}'
