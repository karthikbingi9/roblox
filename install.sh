#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if command -v apt-get >/dev/null; then
  admin=()
  if [ "$(id -u)" != 0 ]; then admin=(sudo); fi
  "${admin[@]}" apt-get update
  "${admin[@]}" apt-get install -y ffmpeg python3-venv libsdl2-2.0-0 libgl1-mesa-dri libegl1 fonts-dejavu-core
fi
python_bin=${PYTHON:-python3}
"$python_bin" -c "import sys; assert (3,11)<=sys.version_info[:2]<(3,15), 'Use Python 3.11 to 3.14'"
"$python_bin" -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
.venv/bin/python run.py --doctor
.venv/bin/python run.py --dry-run >/dev/null
