#!/usr/bin/env bash
# Install Kokoro (kokoro-onnx) into a data dir: a Python venv plus the model and voices.
# Usage: setup_voice.sh [DATA_DIR]   (voice.py runs this in the background on first use)
# ENGLISH_COACH_MODEL=int8|fp16|full picks the model (92 / 177 / 325 MB; default full).
set -euo pipefail
DATA="${1:-${CLAUDE_PLUGIN_DATA:-$HOME/.claude/english-coach}}"
MODEL="${ENGLISH_COACH_MODEL:-full}"
BASE=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
case "$MODEL" in
  int8) MODEL_FILE=kokoro-v1.0.int8.onnx ;;
  fp16) MODEL_FILE=kokoro-v1.0.fp16.onnx ;;
  full) MODEL_FILE=kokoro-v1.0.onnx ;;
  *) echo "unknown ENGLISH_COACH_MODEL: $MODEL" >&2; exit 1 ;;
esac

mkdir -p "$DATA"
LOCK="$DATA/setup.lock"
if ! mkdir "$LOCK" 2>/dev/null; then echo "setup already running ($LOCK)"; exit 0; fi
trap 'rmdir "$LOCK"' EXIT
rm -f "$DATA/ready"
echo "$(date '+%F %T') setup start: $DATA (model $MODEL)"

# kokoro-onnx 0.6.1 needs Python 3.10–3.13.
PY=""
for c in python3.13 python3.12 python3.11 python3.10 /opt/homebrew/bin/python3.13 /usr/local/bin/python3.13; do
  if command -v "$c" >/dev/null 2>&1; then PY=$(command -v "$c"); break; fi
done
[ -n "$PY" ] || { echo "no Python 3.10–3.13 found (try: brew install python@3.13)" >&2; exit 1; }

[ -x "$DATA/venv/bin/python" ] || "$PY" -m venv "$DATA/venv"
"$DATA/venv/bin/pip" install -q --disable-pip-version-check "kokoro-onnx==0.6.1" soundfile

fetch() { # fetch <remote name> <local name>
  [ -s "$DATA/$2" ] && return 0
  curl -fsSL -o "$DATA/$2.part" "$BASE/$1" && mv "$DATA/$2.part" "$DATA/$2"
}
fetch "$MODEL_FILE" kokoro.onnx
fetch voices-v1.0.bin voices.bin

echo '{"text":"Voice is ready.","speed":1.0,"voice":"af_heart","out":"'"$DATA"'/check.wav","data":"'"$DATA"'"}' \
  | "$DATA/venv/bin/python" "$(dirname "$0")/tts.py"
rm -f "$DATA/check.wav"
touch "$DATA/ready"
echo "$(date '+%F %T') setup done"
