#!/usr/bin/env bash
set -euo pipefail
PORT="${FREE_MODELS_GUI_PORT:-18767}"
URL="http://127.0.0.1:${PORT}/"
LOG="/tmp/opencode/free-models-gui.log"
mkdir -p /tmp/opencode

# already running? (verify it's our app)
if curl -fsS --max-time 0.3 "$URL" | grep -q "OpenCode Free Models Dashboard" 2>/dev/null; then
  echo "GUI already running: $URL"
  exit 0
fi

# Find the GUI script: prefer copy in same directory, then fallback to common locations
GUI_SCRIPT="free-models-gui.py"
if [ ! -x "$(dirname "$0")/$GUI_SCRIPT" ]; then
  for candidate in "$HOME/.config/opencode/free-models-gui.py" "/usr/local/bin/free-models-gui.py"; do
    if [ -x "$candidate" ]; then
      GUI_SCRIPT="$candidate"
      break
    fi
  done
fi

nohup python3 "$(dirname "$0")/$GUI_SCRIPT" --no-open >"$LOG" 2>&1 &
# wait briefly
for i in 1 2 3 4 5; do
  if curl -fsS --max-time 0.3 "$URL" | grep -q "OpenCode Free Models Dashboard" 2>/dev/null; then
    echo "GUI started: $URL"
    exit 0
  fi
  sleep 0.2
done
echo "GUI launch attempted (log: $LOG) URL: $URL"
