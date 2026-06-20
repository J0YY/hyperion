#!/bin/bash
# Render every chapter at 1080p30 and stitch them into one film, in order.
set -e
cd "$(dirname "$0")"
MANIM=".venv/bin/manim"
Q="-qh --fps 30"   # 1080p, 30fps

# ordered (file, class)
SCENES=(
  "scene00_title.py:S00Title"
  "scene01_metaphor.py:S01_Metaphor"
  "scene02_chaos.py:S02_Chaos"
  "scene03_setup.py:S03_Setup"
  "scene04_potential.py:S04_Potential"
  "scene05_motion.py:S05_Motion"
  "scene06_jacobi.py:S06_Jacobi"
  "scene07_lagrange.py:S07_Lagrange"
  "scene08_gates.py:S08_Gates"
  "scene09_orbits.py:S09_Orbits"
  "scene10_manifolds.py:S10_Manifolds"
  "scene11_connections.py:S11_Connections"
  "scene12_network.py:S12_Network"
  "scene13_whynow.py:S13_WhyNow"
)

RENDER=${1:-all}   # "all" to render, "concat" to only stitch existing

LIST=/tmp/hyperion_concat.txt
: > "$LIST"
for entry in "${SCENES[@]}"; do
  file="${entry%%:*}"; cls="${entry##*:}"
  base="${file%.py}"
  out="media/videos/${base}/1080p30/${cls}.mp4"
  if [ "$RENDER" = "all" ]; then
    echo "=== rendering $cls ==="
    $MANIM $Q --disable_caching "scenes/${file}" "$cls"
  fi
  if [ ! -f "$out" ]; then echo "MISSING: $out" >&2; exit 1; fi
  echo "file '$(pwd)/${out}'" >> "$LIST"
done

echo "=== concatenating ==="
ffmpeg -y -f concat -safe 0 -i "$LIST" -c:v libx264 -pix_fmt yuv420p -crf 18 -preset medium hyperion_film.mp4
echo "DONE -> $(pwd)/hyperion_film.mp4"
ffprobe -v error -show_entries format=duration -of csv=p=0 hyperion_film.mp4
