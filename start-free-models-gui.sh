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

nohup /home/imash/miniforge3/bin/python3 /home/imash/.config/opencode/free-models-gui.py --no-open >"$LOG" 2>&1 &
# wait briefly
for i in 1 2 3 4 5; do
  if curl -fsS --max-time 0.3 "$URL" | grep -q "OpenCode Free Models Dashboard" 2>/dev/null; then
    echo "GUI started: $URL"
    exit 0
  fi
  sleep 0.2
done
echo "GUI launch attempted (log: $LOG) URL: $URL"
