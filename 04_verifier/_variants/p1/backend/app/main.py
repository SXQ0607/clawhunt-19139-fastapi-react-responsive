"""TravelDesk 后端入口：API + 前端静态资源 + SPA 回退。"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .routers import requests as requests_router
from .seed import ensure_seed

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_seed()
    yield


app = FastAPI(title="TravelDesk", lifespan=lifespan)

app.include_router(requests_router.router)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


if STATIC_DIR.is_dir():
    assets = STATIC_DIR / "assets"
    if assets.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets)), name="assets")


@app.get("/{full_path:path}")
def spa_fallback(full_path: str):
    """SPA 回退：非 API 路径统一返回前端 index.html。"""
    if full_path.startswith("api"):
        raise HTTPException(status_code=404, detail="not found")
    index = STATIC_DIR / "index.html"
    if index.is_file():
        return FileResponse(index)
    raise HTTPException(status_code=404, detail="index.html not built")
