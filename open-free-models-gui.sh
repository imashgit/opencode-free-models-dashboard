#!/usr/bin/env bash
set -euo pipefail
PORT="${FREE_MODELS_GUI_PORT:-18767}"
URL="http://127.0.0.1:${PORT}/"

# Ensure GUI is running first (with wait)
"$HOME/.config/opencode/start-free-models-gui.sh" >/dev/null 2>&1 || true

# Wait for server to be ready (up to 10 seconds)
for i in $(seq 1 20); do
  if curl -fsS --max-time 0.5 "$URL" >/dev/null 2>&1; then
    break
  fi
  sleep 0.5
done

# Open in a NEW window when possible (so it's noticeable even if browser is already open)
if command -v google-chrome >/dev/null 2>&1; then
  google-chrome --new-window "$URL" >/dev/null 2>&1 & disown || true
elif command -v google-chrome-stable >/dev/null 2>&1; then
  google-chrome-stable --new-window "$URL" >/dev/null 2>&1 & disown || true
elif command -v chromium-browser >/dev/null 2>&1; then
  chromium-browser --new-window "$URL" >/dev/null 2>&1 & disown || true
elif command -v chromium >/dev/null 2>&1; then
  chromium --new-window "$URL" >/dev/null 2>&1 & disown || true
elif command -v brave-browser >/dev/null 2>&1; then
  brave-browser --new-window "$URL" >/dev/null 2>&1 & disown || true
elif command -v firefox >/dev/null 2>&1; then
  firefox --new-window "$URL" >/dev/null 2>&1 & disown || true
fi
# Fallback
if command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$URL" >/dev/null 2>&1 & disown || true
fi
/home/imash/miniforge3/bin/python3 -m webbrowser "$URL" >/dev/null 2>&1 & disown || true
