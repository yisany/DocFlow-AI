from typing import Any, Literal

from pydantic import BaseModel, Field

from docflow_api.services.answer_generation import AnswerEvent
from docflow_api.services.conversations import CitationInput

ChatEventType = Literal["start", "delta", "citation", "done", "error"]


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)


class ChatCitationPayload(BaseModel):
    document_id: str | None = None
    document_version_id: str | None = None
    document_title: str | None = None
    section_title: str | None = None
    chunk_id: str | None = None
    excerpt: str | None = None
    rank: int
    source_snapshot: dict[str, Any] | None = None


class ChatSseEvent(BaseModel):
    conversation_id: str
    message_id: str | None = None
    event_type: ChatEventType
    delta: str | None = None
    answer: str | None = None
    citation: ChatCitationPayload | None = None
    error_message: str | None = None


def chat_sse_events_from_answer_event(
    conversation_id: str,
    event: AnswerEvent,
) -> list[ChatSseEvent]:
    if event.type == "started":
        return [
            ChatSseEvent(
                conversation_id=conversation_id,
                message_id=event.message_id,
                event_type="start",
            )
        ]
    if event.type == "delta":
        return [
            ChatSseEvent(
                conversation_id=conversation_id,
                message_id=event.message_id,
                event_type="delta",
                delta=event.content or "",
            )
        ]
    if event.type == "citations":
        return [
            ChatSseEvent(
                conversation_id=conversation_id,
                message_id=event.message_id,
                event_type="citation",
                citation=chat_citation_payload(citation),
            )
            for citation in event.citations or []
        ]
    if event.type == "completed":
        return [
            ChatSseEvent(
                conversation_id=conversation_id,
                message_id=event.message_id,
                event_type="done",
                answer=event.content or "",
            )
        ]
    if event.type == "error":
        return [
            ChatSseEvent(
                conversation_id=conversation_id,
                message_id=event.message_id,
                event_type="error",
                error_message=sanitize_error_message(event.error_message),
            )
        ]
    return []


def serialize_sse_event(event: ChatSseEvent) -> str:
    return f"event: {event.event_type}\ndata: {event.model_dump_json()}\n\n"


def chat_citation_payload(citation: CitationInput) -> ChatCitationPayload:
    return ChatCitationPayload(
        document_id=citation.document_id,
        document_version_id=citation.document_version_id,
        document_title=citation.document_title,
        section_title=citation.section_title,
        chunk_id=citation.chunk_id,
        excerpt=citation.excerpt,
        rank=citation.rank,
        source_snapshot=citation.source_snapshot,
    )


def sanitize_error_message(message: str | None) -> str:
    if not message:
        return "chat stream failed"
    return message[:500]
