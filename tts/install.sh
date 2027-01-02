#!/usr/bin/env bash
# Kokoro + Piper TTS, offline and free. Ubuntu: sudo apt install -y python3-venv curl ; bash install.sh
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p models
[ -d venv ] || python3 -m venv venv
venv/bin/pip install -q "piper-tts<2" kokoro-onnx soundfile
get(){ [ -s "models/$1" ] || { curl -fL --retry 3 -sS -o "models/$1.part" "$2" && mv "models/$1.part" "models/$1"; }; echo "ok $1"; }
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
P=https://huggingface.co/rhasspy/piper-voices/resolve/main
get kokoro-v1.0.int8.onnx $K/kokoro-v1.0.int8.onnx
get voices-v1.0.bin $K/voices-v1.0.bin
for v in ar/ar_JO/kareem/medium/ar_JO-kareem-medium en/en_US/ryan/medium/en_US-ryan-medium; do
  get "$(basename $v).onnx" $P/$v.onnx; get "$(basename $v).onnx.json" $P/$v.onnx.json
done
