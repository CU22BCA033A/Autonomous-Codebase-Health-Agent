#!/bin/bash
# Renders every ray-traced location and animation once. Finished animation frames are skipped, so it can be resumed.
cd "$(dirname "$0")/.." && B=.venv-blender/bin/python && .venv/bin/python tools/photoscans.py && $B blender/figure.py && $B blender/standin.py && $B blender/physics.py && $B blender/journeys.py && for n in relic forest; do bash blender/smooth.sh $n; done; $B blender/render_sets.py
