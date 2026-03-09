"""Broadcast new readings to all connected WebSocket clients."""

import asyncio
import json
from typing import Set

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: Set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self._connections.discard(websocket)

    async def broadcast_reading(self, reading: dict) -> None:
        """Send a new reading to all connected clients."""
        msg = json.dumps(reading)
        dead: set[WebSocket] = set()
        async with self._lock:
            for ws in self._connections:
                try:
                    await ws.send_text(msg)
                except Exception:
                    dead.add(ws)
        for ws in dead:
            self._connections.discard(ws)


manager = ConnectionManager()
