from uuid import UUID, uuid4
from datetime import datetime

import aiosqlite
from fastapi import APIRouter, Depends, HTTPException

from ..auth import require_token
from ..db import DB_PATH
from ..models import Agent, AgentRegister

router = APIRouter(dependencies=[Depends(require_token)])


@router.post("/", response_model=Agent)
async def register_agent(data: AgentRegister) -> Agent:
    agent_id = str(uuid4())
    now = datetime.utcnow().isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO agents (id, name, gateway_url, gateway_token, session_key, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (
                agent_id,
                data.name,
                data.gateway_url,
                data.gateway_token,
                data.session_key,
                now,
            ),
        )
        await db.commit()

    # Start a gateway subscription for the new agent
    from ..main import get_subscriptions, on_agent_response
    from ..services.gateway_ws import GatewaySubscription

    subs = get_subscriptions()
    sub = GatewaySubscription(
        agent_id, data.gateway_url, data.gateway_token, on_agent_response
    )
    sub.start()
    subs[agent_id] = sub

    return Agent(
        id=UUID(agent_id),
        name=data.name,
        gateway_url=data.gateway_url,
        session_key=data.session_key,
        created_at=datetime.fromisoformat(now),
    )


@router.get("/", response_model=list[Agent])
async def list_agents() -> list[Agent]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT id, name, gateway_url, session_key, created_at FROM agents ORDER BY created_at DESC"
        )
        rows = await cursor.fetchall()
    return [
        Agent(
            id=UUID(row["id"]),
            name=row["name"],
            gateway_url=row["gateway_url"],
            session_key=row["session_key"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )
        for row in rows
    ]


@router.delete("/{agent_id}")
async def delete_agent(agent_id: UUID) -> dict[str, str]:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("DELETE FROM agents WHERE id = ?", (str(agent_id),))
        await db.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Agent not found")

    # Stop the gateway subscription
    from ..main import get_subscriptions

    subs = get_subscriptions()
    sub = subs.pop(str(agent_id), None)
    if sub:
        sub.stop()

    return {"status": "deleted"}
