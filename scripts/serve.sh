#!/usr/bin/env bash
# Start the CursorCloud CV demo API/UI server.
set -euo pipefail

cd "$(dirname "$0")/.."

export PYTHONPATH="src${PYTHONPATH:+:$PYTHONPATH}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"

exec .venv/bin/python -m uvicorn cursorcloud.server:app --host "${HOST}" --port "${PORT}"
