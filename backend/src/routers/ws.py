import os

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()
_connections: list[WebSocket] = []


async def broadcast(data: dict) -> None:
    dead: list[WebSocket] = []
    for ws in _connections:
        try:
            await ws.send_json(data)
        except Exception:
            dead.append(ws)
    for ws in dead:
        _connections.remove(ws)


@router.websocket("/ws")
async def ws_endpoint(websocket: WebSocket, token: str = "") -> None:
    expected = os.environ.get("OPEN_TEAMS_TOKEN", "")
    if expected and token != expected:
        await websocket.close(code=1008)
        return
    await websocket.accept()
    _connections.append(websocket)
    try:
        while True:
            await websocket.receive_text()  # keep alive
    except WebSocketDisconnect:
        _connections.remove(websocket)
