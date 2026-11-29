#!/usr/bin/env bash
# UNO Q üzerinde benchmark ortamını kurar. Repo kökünden çalıştır:  bash board/setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== Sistem"; python3 --version; uname -m; df -h "$HOME" | tail -1
echo "== Debian'da venv ayrı pakettir"
sudo apt-get update -qq && sudo apt-get install -y -qq python3-venv
echo "== Sanal ortam: .venv-board"
python3 -m venv .venv-board
source .venv-board/bin/activate
pip install -q -U pip
pip install -q -r board/requirements.txt
python - <<'PY'
from importlib.metadata import version
import cv2, numpy, onnxruntime
from ai_edge_litert.interpreter import Interpreter
print("KURULUM TAMAM:", {p: version(p) for p in ("numpy", "opencv-python-headless", "ai-edge-litert", "onnxruntime")})
PY
