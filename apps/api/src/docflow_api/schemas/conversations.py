from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ConversationCreateRequest(BaseModel):
    title: str | None = Field(default=None, max_length=255)
    ragflow_dataset_id: str | None = Field(default=None, max_length=128)


class ConversationResponse(BaseModel):
    id: str
    title: str | None = None
    ragflow_dataset_id: str
    created_at: datetime
    updated_at: datetime


class MessageCitationResponse(BaseModel):
    id: str
    message_id: str
    document_id: str | None = None
    document_version_id: str | None = None
    document_title: str | None = None
    section_title: str | None = None
    chunk_id: str | None = None
    excerpt: str | None = None
    rank: int
    source_snapshot: dict[str, Any] | None = None
    created_at: datetime


class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    role: str
    content: str
    status: str
    error_message: str | None = None
    citations: list[MessageCitationResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class ConversationDetailResponse(ConversationResponse):
    messages: list[MessageResponse] = Field(default_factory=list)
