import asyncio
import json
import logging
from typing import Dict, Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from .api.routes import router
from .runtime.poller import poller_instance

logging.basicConfig(level=logging.INFO)

app = FastAPI()
app.include_router(router)
BASE_DIR = Path(__file__).resolve().parents[2]
STATIC_DIR = BASE_DIR / "frontend"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

poll_manager = poller_instance


@app.on_event("startup")
async def startup_event():
    await poll_manager.start()


@app.on_event("shutdown")
async def shutdown_event():
    await poll_manager.stop()


@app.websocket("/ws/live")
async def websocket_live(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            data: Dict[str, Any] = poll_manager.latest_snapshot()
            await ws.send_text(json.dumps(data))
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        return


@app.get("/")
async def root():
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return HTMLResponse(index_path.read_text(encoding="utf-8"))
    return RedirectResponse(url="/static/index.html")


@app.get("/health")
async def health_root():
    return {"status": "ok"}

