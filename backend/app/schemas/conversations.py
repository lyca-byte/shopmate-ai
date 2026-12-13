from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, field_validator

# CONVERSATION SCHEMAS
class ConversationCreate(BaseModel):
    session_id: UUID

class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    session_id: UUID
    created_at: datetime

# MESSAGE SCHEMAS
class MessageCreate(BaseModel):
    conversation_id: UUID
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Message content cannot be empty.")

        return value

class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    conversation_id: UUID
    role: Literal["user", "assistant"]
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime

# CONVERSATION DETAIL SCHEMA
class ConversationWithMessagesResponse(ConversationResponse):
    messages: List[MessageResponse] = Field(default_factory=list)

# CHAT REQUEST SCHEMA
class ChatRequest(BaseModel):
    session_id: UUID
    conversation_id: Optional[UUID] = None
    message: str = Field(min_length=1)

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Chat message cannot be empty.")

        return value


class ChatResponse(BaseModel):
    conversation_id: UUID
    answer: str
    tool_calls: List[Dict[str, Any]] = Field(default_factory=list)
    total_tool_calls: int
