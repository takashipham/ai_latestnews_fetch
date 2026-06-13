#!/usr/bin/env bash
# Wrapper script to start the Flask web app in background and log output.
# Usage: /path/to/start_web_app.sh

set -euo pipefail

BASE_DIR="/Users/hieupham/Documents/Study_AI/vn_stock_tool"
cd "$BASE_DIR"

# Optional: activate virtualenv if you use one
# source venv/bin/activate

export TZ="Asia/Ho_Chi_Minh"

LOG_FILE="$BASE_DIR/web_app.log"
PID_FILE="$BASE_DIR/web_app.pid"

if [ -f "$PID_FILE" ]; then
  if kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    echo "Web app already running with PID $(cat "$PID_FILE")"
    exit 0
  else
    rm -f "$PID_FILE"
  fi
fi

nohup python3 web_app.py >>"$LOG_FILE" 2>&1 &
echo $! > "$PID_FILE"
echo "Started web_app.py (PID $(cat "$PID_FILE")), logs: $LOG_FILE"
