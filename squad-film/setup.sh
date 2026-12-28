#!/usr/bin/env bash
# Installs every free tool the film needs. Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")"
[ -d .venv ] || uv venv -q --python 3.12 .venv
uv pip install -q --python .venv/bin/python -r requirements.txt
npm install --silent
mkdir -p models
get() { [ -s "models/$(basename "$1")" ] || { curl -fsSL "$1" -o "models/tmp.part" && mv models/tmp.part "models/$(basename "$1")"; }; }
G=https://github.com
get $G/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
get $G/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
get $G/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx
[ -s models/midas.onnx ] || { get $G/isl-org/MiDaS/releases/download/v2_1/model-f6b98070.onnx && mv models/model-f6b98070.onnx models/midas.onnx; }
[ -d .venv-blender ] || uv venv -q --python 3.13 .venv-blender
uv pip install -q --python .venv-blender/bin/python bpy==5.3.1 OpenEXR numpy pillow scipy
echo "Ready. Next: bash blender/render_all.sh (once), then .venv/bin/python make_film.py --draft"
