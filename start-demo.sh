#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PY="python3"
if [ -x .venv/bin/python ]; then PY="$(pwd)/.venv/bin/python"; fi
if [ ! -d frontend/node_modules ]; then echo 'Install frontend packages first: (cd frontend && npm install)'; exit 1; fi
(cd backend && "$PY" manage.py runserver 127.0.0.1:8000) &
API_PID=$!
trap 'kill "$API_PID" 2>/dev/null || true' EXIT
(cd frontend && npm run dev)
