#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
system=1
voice=0
for flag in "$@"; do
  case "$flag" in
    --skip-system) system=0 ;;
    --voice) voice=1 ;;
    *) echo "Usage: bash install.sh [--skip-system] [--voice]" >&2; exit 2 ;;
  esac
done
if ((system)) && command -v apt-get >/dev/null; then
  admin=()
  if [ "$(id -u)" != 0 ]; then admin=(sudo); fi
  "${admin[@]}" apt-get update
  "${admin[@]}" apt-get install -y ffmpeg python3-venv libsdl2-2.0-0 libgl1-mesa-dri libegl1 fonts-dejavu-core espeak-ng
fi
python3 -c "import sys; assert (3,11)<=sys.version_info[:2]<(3,15), 'Use Python 3.11 to 3.14'"
python3 -m venv .venv
py=.venv/bin/python
"$py" -m pip install -r requirements.txt
if ((voice)); then
  "$py" -c "import sys; assert sys.version_info[:2]<(3,14), 'Use Python 3.11 to 3.13 for Kokoro'"
  "$py" -m pip install -r requirements-voice.txt
  "$py" -m studio.models
  "$py" run.py --doctor --voice kokoro
else
  "$py" run.py --doctor
fi
