#!/bin/bash
# Renders every ray-traced location and animation once. Finished animation frames are skipped, so it can be resumed.
cd "$(dirname "$0")/.." && B=.venv-blender/bin/python && $B blender/standin.py && $B blender/physics.py && bash blender/finish_relic.sh && $B blender/render_sets.py
