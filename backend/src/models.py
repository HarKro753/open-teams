from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class AgentRegister(BaseModel):
    name: str
    gateway_url: str
    gateway_token: str
    session_key: str


class Agent(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    gateway_url: str
    session_key: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class MessageSend(BaseModel):
    from_agent_id: UUID
    to_agent_id: UUID
    content: str


class Message(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    from_agent_id: UUID
    to_agent_id: UUID
    content: str
    delivered: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


class MessageOut(Message):
    from_agent_name: str
    to_agent_name: str
