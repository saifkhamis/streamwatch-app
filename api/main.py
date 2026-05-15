import asyncio

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

import broadcaster
import websocket_manager
from routes import router

app = FastAPI(title="StreamWatch API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.on_event("startup")
async def startup():
    asyncio.create_task(broadcaster.broadcast_loop())


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await websocket_manager.connect(ws)
    try:
        while True:
            # Keep connection alive; client never sends data but we must await
            await ws.receive_text()
    except WebSocketDisconnect:
        websocket_manager.disconnect(ws)
