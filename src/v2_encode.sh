#!/bin/bash
# Encode v2 frames + v2 mix. Output defaults to the v2 file; v1 is never written.
cd "$(dirname "$0")/.."
OUT=${1:-guaba-family-ad-v2.mp4}
ffmpeg -v error -y -framerate 30 -i v2/frames/f%05d.png -i v2/audio/mix_v2.wav -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
