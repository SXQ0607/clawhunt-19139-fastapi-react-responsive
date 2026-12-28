#!/usr/bin/env bash
# 启动后端（FastAPI + 静态资源托管）。默认 http://127.0.0.1:8000
set -euo pipefail
cd "$(dirname "$0")/.."
cd backend
PY="${PYTHON:-$(command -v python || command -v python3)}"
exec "$PY" -m uvicorn app.main:app --host 127.0.0.1 --port "${PORT:-8000}"
