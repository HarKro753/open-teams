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
async def ws_endpoint(websocket: WebSocket) -> None:
    await websocket.accept()
    _connections.append(websocket)
    try:
        while True:
            await websocket.receive_text()  # keep alive
    except WebSocketDisconnect:
        _connections.remove(websocket)
