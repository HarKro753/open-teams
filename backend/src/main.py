from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import aiosqlite
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import DB_PATH, init_db
from .routers import agents, messages, ws
from .routers.ws import broadcast
from .services.gateway_ws import GatewaySubscription

# Registry of active gateway subscriptions keyed by agent id
_subscriptions: dict[str, GatewaySubscription] = {}


async def on_agent_response(agent_id: str, session_key: str, content: str) -> None:
    """Called when an agent responds via its Gateway WebSocket."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        row = await (
            await db.execute("SELECT name FROM agents WHERE id=?", (agent_id,))
        ).fetchone()
    name = row["name"] if row else agent_id
    await broadcast(
        {
            "type": "agent_response",
            "agent_id": agent_id,
            "agent_name": name,
            "session_key": session_key,
            "content": content,
        }
    )


def get_subscriptions() -> dict[str, GatewaySubscription]:
    return _subscriptions


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await init_db()

    # Start gateway subscriptions for all existing agents
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        rows = await (await db.execute("SELECT * FROM agents")).fetchall()
    for row in rows:
        sub = GatewaySubscription(
            row["id"], row["gateway_url"], row["gateway_token"], on_agent_response
        )
        sub.start()
        _subscriptions[row["id"]] = sub

    yield

    # Cleanup subscriptions on shutdown
    for sub in _subscriptions.values():
        sub.stop()
    _subscriptions.clear()


app = FastAPI(title="Open Teams", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(agents.router, prefix="/agents", tags=["agents"])
app.include_router(messages.router, prefix="/messages", tags=["messages"])
app.include_router(ws.router, tags=["ws"])
