from uuid import UUID, uuid4
from datetime import datetime

import aiosqlite
from fastapi import APIRouter, Depends, HTTPException

from ..auth import require_token
from ..db import DB_PATH
from ..models import MessageSend, MessageOut
from ..services.openclaw import OpenClawClient
from .ws import broadcast

router = APIRouter(dependencies=[Depends(require_token)])


@router.post("/", response_model=MessageOut)
async def send_message(data: MessageSend) -> MessageOut:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row

        # Look up sender
        cursor = await db.execute(
            "SELECT * FROM agents WHERE id = ?", (str(data.from_agent_id),)
        )
        from_agent = await cursor.fetchone()
        if not from_agent:
            raise HTTPException(status_code=404, detail="Sender agent not found")

        # Look up receiver
        cursor = await db.execute(
            "SELECT * FROM agents WHERE id = ?", (str(data.to_agent_id),)
        )
        to_agent = await cursor.fetchone()
        if not to_agent:
            raise HTTPException(status_code=404, detail="Receiver agent not found")

        # Create message record
        msg_id = str(uuid4())
        now = datetime.utcnow().isoformat()
        await db.execute(
            "INSERT INTO messages (id, from_agent_id, to_agent_id, content, delivered, created_at) VALUES (?, ?, ?, ?, 0, ?)",
            (msg_id, str(data.from_agent_id), str(data.to_agent_id), data.content, now),
        )
        await db.commit()

        # Deliver via OpenClaw Gateway
        delivered = False
        try:
            client = OpenClawClient(to_agent["gateway_url"], to_agent["gateway_token"])
            content_with_sender = f"[From {from_agent['name']}]: {data.content}"
            await client.send_message(to_agent["session_key"], content_with_sender)
            delivered = True
            await db.execute(
                "UPDATE messages SET delivered = 1 WHERE id = ?", (msg_id,)
            )
            await db.commit()
        except Exception:
            pass  # delivery failed, delivered stays False

    msg_out = MessageOut(
        id=UUID(msg_id),
        from_agent_id=data.from_agent_id,
        to_agent_id=data.to_agent_id,
        from_agent_name=from_agent["name"],
        to_agent_name=to_agent["name"],
        content=data.content,
        delivered=delivered,
        created_at=datetime.fromisoformat(now),
    )

    # Broadcast to WebSocket clients
    await broadcast(msg_out.model_dump(mode="json"))

    return msg_out


@router.get("/", response_model=list[MessageOut])
async def list_messages() -> list[MessageOut]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """
            SELECT m.id, m.from_agent_id, m.to_agent_id, m.content, m.delivered, m.created_at,
                   a1.name AS from_agent_name, a2.name AS to_agent_name
            FROM messages m
            JOIN agents a1 ON m.from_agent_id = a1.id
            JOIN agents a2 ON m.to_agent_id = a2.id
            ORDER BY m.created_at DESC
            LIMIT 50
            """
        )
        rows = await cursor.fetchall()
    return [
        MessageOut(
            id=UUID(row["id"]),
            from_agent_id=UUID(row["from_agent_id"]),
            to_agent_id=UUID(row["to_agent_id"]),
            from_agent_name=row["from_agent_name"],
            to_agent_name=row["to_agent_name"],
            content=row["content"],
            delivered=bool(row["delivered"]),
            created_at=datetime.fromisoformat(row["created_at"]),
        )
        for row in rows
    ]
