#!/bin/bash
# Renders every ray-traced location and animation once. Finished animation frames are skipped, so it can be resumed.
# Needs cast/brand/jersey_front.png: it is printed on every figure, flag and banner.
cd "$(dirname "$0")/.." && B=.venv-blender/bin/python && .venv/bin/python tools/photoscans.py && $B blender/people.py && $B blender/standin.py && $B blender/physics.py && $B blender/journeys.py || exit 1
for n in relic forest; do bash blender/smooth.sh $n; done
for n in a_cup p01 p02 p03 a_lights p04 a_block p05 p06 p07 p08 p09 p10 p11 p12 p13 p14 p15 p16 a_roar; do $B blender/titans.py $n || exit 1; done
for n in a_cup p01 p02 p03 a_lights a_block p07 p09 p12 a_roar; do $B blender/titans.py $n --alt || exit 1; done   # second angles
$B blender/render_sets.py
