#!/usr/bin/env bash
# Wrapper: start Free Models GUI dashboard and open it in a new browser window, then launch real opencode.
REAL_OPENCODE="/usr/bin/opencode"
OPEN_GUI="$HOME/.config/opencode/open-free-models-gui.sh"

if [ -x "$OPEN_GUI" ]; then
  "$OPEN_GUI" >/dev/null 2>&1 || true
fi

exec "$REAL_OPENCODE" "$@"
