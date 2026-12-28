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
# Kannada voices: AI4Bharat Indic-TTS (MIT), 1.5 GB, runs offline
[ -d .venv-tts ] || uv venv -q --python 3.13 .venv-tts
uv pip install -q --python .venv-tts/bin/python torch==2.16.0 torchaudio==2.11.1 torchcodec==1.0.0 coqui-tts==0.29.0 "transformers<5" soundfile numpy
[ -d models/kn/kn ] || { get $G/AI4Bharat/Indic-TTS/releases/download/v1-checkpoints-release/kn.zip; mkdir -p models/kn; .venv/bin/python -I -m zipfile -e models/kn.zip models/kn; rm models/kn.zip; }
# People: 13 adults from Microsoft Rocketbox (MIT)
R=models/rocketbox
if [ ! -d $R ]; then
  git clone -q --filter=blob:none --no-checkout --depth 1 $G/microsoft/Microsoft-Rocketbox $R
  A=$(.venv/bin/python -c "import re; print(' '.join(sorted({'Assets/Avatars/Adults/'+x for x in re.findall(r'(?:Male|Female)_Adult_[0-9]+', open('blender/people.py').read())})))")
  git -C $R sparse-checkout set $A && git -C $R checkout -q
fi
echo "Ready. Next: bash blender/render_all.sh (once), then .venv/bin/python make_film.py --draft"
