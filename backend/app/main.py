"""FastAPI app: REST + WebSocket for fermentation data; MQTT runs in background."""

import asyncio
import logging
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db, get_recent_readings, DB_PATH
from app.websocket_manager import manager as ws_manager
from app import mqtt_client as mqtt_client_module
from app.mqtt_client import run_mqtt_loop_with_reconnect, request_shutdown

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")

mqtt_thread: threading.Thread | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    from app.mqtt_client import set_main_loop
    set_main_loop(asyncio.get_running_loop())
    global mqtt_thread
    mqtt_thread = threading.Thread(target=run_mqtt_loop_with_reconnect, daemon=True)
    mqtt_thread.start()
    yield
    request_shutdown()


app = FastAPI(title="Fermentation Data API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.get("/api/debug")
async def api_debug() -> dict:
    """Diagnostics: DB path, row count, MQTT message counters."""
    import sqlite3
    try:
        with sqlite3.connect(DB_PATH) as db:
            (row_count,) = db.execute("SELECT COUNT(*) FROM readings").fetchone()
    except Exception as e:
        row_count = None
        db_error = str(e)
    else:
        db_error = None
    return {
        "db_path": DB_PATH,
        "readings_count": row_count,
        "db_error": db_error,
        "mqtt_messages_received": mqtt_client_module.messages_received,
        "mqtt_messages_persisted": mqtt_client_module.messages_persisted,
    }


@app.get("/api/readings")
async def api_readings(
    fermentor_id: str | None = Query(None, description="Filter by fermentor"),
    metric: str | None = Query(None, description="Filter by metric (temperature, ph)"),
    limit: int = Query(500, ge=1, le=5000),
) -> list:
    """Return recent readings (for initial chart load / history)."""
    rows = await get_recent_readings(fermentor_id=fermentor_id, metric=metric, limit=limit)
    return rows


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await ws_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        ws_manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
