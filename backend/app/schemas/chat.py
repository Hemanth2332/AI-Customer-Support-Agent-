from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import DecisionPayload


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=3)
    message: str = Field(min_length=1)


class ChatMessage(BaseModel):
    role: str
    message: str
    timestamp: datetime


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    decision: DecisionPayload | None = None
    current_step: str
    messages: list[ChatMessage]
