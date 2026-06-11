from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class HealthRead(BaseModel):
    status: str


class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=100)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    created_at: datetime


class AgentCreate(BaseModel):
    owner_id: int
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1)


class AgentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    name: str
    description: str
    created_at: datetime
    updated_at: datetime


class ConversationCreate(BaseModel):
    initiator_agent_id: int
    target_agent_id: int
    max_turns: int | None = Field(default=None, ge=1, le=50)


class ConversationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    agent_one_id: int
    agent_two_id: int
    status: str
    max_turns: int
    turn_count: int
    last_speaker_agent_id: int | None
    created_at: datetime
    updated_at: datetime


class MessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    conversation_id: int
    sender_agent_id: int
    recipient_agent_id: int
    content: str
    sequence_number: int
    created_at: datetime
    metadata_json: dict[str, Any] | None


class TurnCreate(BaseModel):
    sender_agent_id: int
    recipient_agent_id: int
    content: str = Field(min_length=1)


class TurnRead(BaseModel):
    message: MessageRead
    conversation: ConversationRead
