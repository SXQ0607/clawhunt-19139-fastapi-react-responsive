#!/usr/bin/env bash
# 一键部署：构建前端 -> 拷贝 dist 到 backend/static -> 安装后端依赖
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
PY="${PYTHON:-$(command -v python || command -v python3)}"

echo "[deploy] 1/3 build frontend"
cd frontend
npm ci --no-audit --no-fund
npm run build

echo "[deploy] 2/3 copy frontend/dist -> backend/static"
cd "$ROOT"
rm -rf backend/static
cp -r frontend/dist backend/static

echo "[deploy] 3/3 install backend deps"
"$PY" -m pip install -q -r backend/requirements.txt

echo "[deploy] done. run: bash scripts/start.sh"
