#!/usr/bin/env bash
set -euo pipefail
PORT="${FREE_MODELS_GUI_PORT:-18767}"
URL="http://127.0.0.1:${PORT}/"

# Ensure GUI is running
"$HOME/.config/opencode/start-free-models-gui.sh" >/dev/null 2>&1 || true

# Open in a NEW window when possible (so it's noticeable even if browser is already open)
if command -v google-chrome >/dev/null 2>&1; then
  google-chrome --new-window "$URL" >/dev/null 2>&1 & disown || true
  exit 0
fi
if command -v google-chrome-stable >/dev/null 2>&1; then
  google-chrome-stable --new-window "$URL" >/dev/null 2>&1 & disown || true
  exit 0
fi
if command -v chromium-browser >/dev/null 2>&1; then
  chromium-browser --new-window "$URL" >/dev/null 2>&1 & disown || true
  exit 0
fi
if command -v chromium >/dev/null 2>&1; then
  chromium --new-window "$URL" >/dev/null 2>&1 & disown || true
  exit 0
fi
if command -v brave-browser >/dev/null 2>&1; then
  brave-browser --new-window "$URL" >/dev/null 2>&1 & disown || true
  exit 0
fi
if command -v firefox >/dev/null 2>&1; then
  firefox --new-window "$URL" >/dev/null 2>&1 & disown || true
  exit 0
fi
# Fallback
if command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$URL" >/dev/null 2>&1 & disown || true
  exit 0
fi
python3 -m webbrowser "$URL" >/dev/null 2>&1 & disown || true
