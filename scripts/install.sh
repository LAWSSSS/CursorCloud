#!/usr/bin/env bash
# Idempotent repository bootstrap for the CursorCloud CV demo.
# Ensures python venv support, then creates a local virtualenv and installs
# pinned dependencies. Safe to run repeatedly.
set -euo pipefail

cd "$(dirname "$0")/.."

PYTHON_BIN="${PYTHON_BIN:-python3}"
VENV_DIR=".venv"

# The default base image ships Python 3.12 without the venv/ensurepip module.
# Install it once if missing (idempotent; no-op when already present).
if ! "${PYTHON_BIN}" -c "import ensurepip" >/dev/null 2>&1; then
  echo "[install] installing python3-venv (ensurepip missing)"
  export DEBIAN_FRONTEND=noninteractive
  sudo apt-get update
  sudo apt-get install -y --no-install-recommends python3-venv
fi

if [ ! -x "${VENV_DIR}/bin/python" ]; then
  echo "[install] creating virtualenv at ${VENV_DIR}"
  "${PYTHON_BIN}" -m venv "${VENV_DIR}"
fi

echo "[install] upgrading pip"
"${VENV_DIR}/bin/python" -m pip install --upgrade pip >/dev/null

echo "[install] installing pinned dependencies"
"${VENV_DIR}/bin/python" -m pip install -r requirements.txt

echo "[install] done"
"${VENV_DIR}/bin/python" -c "import fastapi, uvicorn, numpy, PIL; print('deps ok')"
