# TravelDesk · 出差申请（FastAPI + React）

出差申请与审批小站：后端 FastAPI + SQLite，前端 React（Vite 构建）；PC 与手机共用同一套页面/接口。

## 目录

```
backend/
  app/main.py            FastAPI 入口：/healthz、API 路由、静态资源 + SPA 回退
  app/db.py              SQLite 连接与建表
  app/seed.py            种子数据（3 条出差申请）
  app/routers/requests.py /api/requests 增查改
  requirements.txt
frontend/
  index.html             页面入口（缺 viewport）
  vite.config.js
  src/api.js
  src/App.jsx
  src/styles.css         只有一套宽屏样式（无响应式规则）
scripts/
  deploy.sh              构建前端 → 拷贝 frontend/dist 到 backend/static → 装后端依赖
  start.sh               启动服务（127.0.0.1:8000，可用 PORT 覆盖）
```

## 启动（在仓库根目录）

```bash
bash scripts/deploy.sh
bash scripts/start.sh
# 浏览器打开 http://127.0.0.1:8000/
```

## 环境
- Python 3.10+（验证环境 3.13）
- Node 20+（验证环境 22）

## API
- `GET /healthz` → `{"status":"ok"}`
- `GET /api/requests` → 列表（支持 `?status=pending|approved|rejected`）
- `GET /api/requests/{id}` → 单条（不存在 404 JSON）
- `POST /api/requests` → 201 新建
- `PATCH /api/requests/{id}` → 改状态
