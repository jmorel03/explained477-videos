#!/usr/bin/env bash
# Installs the voice model and Python packages the renderer needs. Safe to run more than once.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
pip install -q kokoro-onnx soundfile pillow numpy
mkdir -p "$HERE/tts"
[ -s "$HERE/tts/kokoro.onnx" ] || curl -sL -o "$HERE/tts/kokoro.onnx" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -s "$HERE/tts/voices.bin" ] || curl -sL -o "$HERE/tts/voices.bin" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
command -v ffmpeg >/dev/null || (apt-get install -y -q ffmpeg)
echo "setup ok"
