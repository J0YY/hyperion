#!/bin/bash
# Render the 2-minute cut at 1080p30 and stitch into one film.
set -e
cd "$(dirname "$0")"
MANIM=".venv/bin/manim"
SCENES=(C1_Premise C2_Potential C3_Dynamics C4_Gates C5_Currents C6_Network)
LIST=/tmp/hyperion_concise_concat.txt
: > "$LIST"
for C in "${SCENES[@]}"; do
  echo "=== rendering $C ==="
  $MANIM -qh --fps 30 --disable_caching scenes/concise.py "$C"
  out="media/videos/concise/1080p30/${C}.mp4"
  [ -f "$out" ] || { echo "MISSING $out" >&2; exit 1; }
  echo "file '$(pwd)/${out}'" >> "$LIST"
done
echo "=== concatenating ==="
ffmpeg -y -f concat -safe 0 -i "$LIST" -c:v libx264 -pix_fmt yuv420p -crf 18 -preset medium hyperion_explainer.mp4
echo "DONE -> $(pwd)/hyperion_explainer.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 hyperion_explainer.mp4
