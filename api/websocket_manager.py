import json
from typing import Any

from fastapi import WebSocket

import cache as redis_cache

_connections: set[WebSocket] = set()


async def connect(ws: WebSocket) -> None:
    await ws.accept()
    _connections.add(ws)

    # Send the last 60 windows immediately so the chart isn't empty
    history = await redis_cache.get_history(60)
    if history:
        await ws.send_text(json.dumps({"type": "history", "windows": history}))


def disconnect(ws: WebSocket) -> None:
    _connections.discard(ws)


async def broadcast(message: dict[str, Any]) -> None:
    if not _connections:
        return
    payload = json.dumps(message, default=str)
    dead: set[WebSocket] = set()
    for ws in list(_connections):
        try:
            await ws.send_text(payload)
        except Exception:
            dead.add(ws)
    for ws in dead:
        _connections.discard(ws)
