from dataclasses import dataclass
from typing import Any

from docflow_shared import MessageRole, MessageStatus
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from docflow_api.db import Conversation, Document, DocumentVersion, Message, MessageCitation


class ConversationServiceError(ValueError):
    pass


@dataclass(frozen=True)
class CitationInput:
    document_id: str | None = None
    document_version_id: str | None = None
    document_title: str | None = None
    section_title: str | None = None
    chunk_id: str | None = None
    excerpt: str | None = None
    rank: int = 0
    source_snapshot: dict[str, Any] | None = None


def create_conversation(
    session: Session,
    *,
    ragflow_dataset_id: str,
    title: str | None = None,
) -> Conversation:
    dataset_id = ragflow_dataset_id.strip()
    if not dataset_id:
        raise ConversationServiceError("ragflow dataset id is required")

    conversation = Conversation(
        title=title.strip() if title and title.strip() else None,
        ragflow_dataset_id=dataset_id,
    )
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation


def get_conversation(session: Session, conversation_id: str) -> Conversation | None:
    return session.get(Conversation, conversation_id)


def list_conversations(
    session: Session,
    *,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[Conversation], int]:
    total = session.scalar(select(func.count()).select_from(Conversation)) or 0
    conversations = list(
        session.scalars(
            select(Conversation)
            .order_by(Conversation.updated_at.desc(), Conversation.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    )
    return conversations, total


def append_message(
    session: Session,
    *,
    conversation_id: str,
    role: MessageRole,
    content: str,
    status: MessageStatus | None = None,
) -> Message:
    if session.get(Conversation, conversation_id) is None:
        raise ConversationServiceError("conversation not found")
    normalized_content = content.strip()
    if not normalized_content and role != MessageRole.ASSISTANT:
        raise ConversationServiceError("message content is required")

    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=normalized_content,
        status=status or default_status_for_role(role),
    )
    session.add(message)
    session.commit()
    session.refresh(message)
    return message


def append_user_message(session: Session, *, conversation_id: str, content: str) -> Message:
    return append_message(
        session,
        conversation_id=conversation_id,
        role=MessageRole.USER,
        content=content,
        status=MessageStatus.COMPLETED,
    )


def create_assistant_message(
    session: Session,
    *,
    conversation_id: str,
    content: str = "",
    status: MessageStatus = MessageStatus.PENDING,
) -> Message:
    if status not in {
        MessageStatus.PENDING,
        MessageStatus.STREAMING,
        MessageStatus.COMPLETED,
        MessageStatus.FAILED,
        MessageStatus.CANCELLED,
    }:
        raise ConversationServiceError("invalid assistant message status")
    return append_message(
        session,
        conversation_id=conversation_id,
        role=MessageRole.ASSISTANT,
        content=content,
        status=status,
    )


def complete_assistant_message(
    session: Session,
    *,
    message_id: str,
    content: str,
    citations: list[CitationInput] | None = None,
) -> Message:
    message = require_assistant_message(session, message_id)
    normalized_content = content.strip()
    if not normalized_content:
        raise ConversationServiceError("assistant content is required")

    message.content = normalized_content
    message.status = MessageStatus.COMPLETED
    message.error_message = None
    if citations is not None:
        replace_message_citations(session, message, citations)
    session.commit()
    session.refresh(message)
    return message


def fail_assistant_message(session: Session, *, message_id: str, error_message: str) -> Message:
    message = require_assistant_message(session, message_id)
    normalized_error = error_message.strip()
    if not normalized_error:
        raise ConversationServiceError("error message is required")

    message.status = MessageStatus.FAILED
    message.error_message = normalized_error[:500]
    session.commit()
    session.refresh(message)
    return message


def save_message_citations(
    session: Session,
    *,
    message_id: str,
    citations: list[CitationInput],
) -> list[MessageCitation]:
    message = require_assistant_message(session, message_id)
    replace_message_citations(session, message, citations)
    session.commit()
    session.refresh(message)
    return list(message.citations)


def list_messages(session: Session, conversation_id: str) -> list[Message] | None:
    if session.get(Conversation, conversation_id) is None:
        return None
    return list(
        session.scalars(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at, Message.id)
        )
    )


def default_status_for_role(role: MessageRole) -> MessageStatus:
    if role == MessageRole.ASSISTANT:
        return MessageStatus.PENDING
    return MessageStatus.COMPLETED


def require_assistant_message(session: Session, message_id: str) -> Message:
    message = session.get(Message, message_id)
    if message is None:
        raise ConversationServiceError("message not found")
    if message.role != MessageRole.ASSISTANT:
        raise ConversationServiceError("only assistant messages can be updated")
    return message


def replace_message_citations(
    session: Session,
    message: Message,
    citations: list[CitationInput],
) -> None:
    message.citations.clear()
    for citation in citations:
        validate_citation_target(session, citation)
        message.citations.append(
            MessageCitation(
                document_id=citation.document_id,
                document_version_id=citation.document_version_id,
                document_title=normalize_optional(citation.document_title),
                section_title=normalize_optional(citation.section_title),
                chunk_id=normalize_optional(citation.chunk_id),
                excerpt=normalize_optional(citation.excerpt),
                rank=citation.rank,
                source_snapshot=citation.source_snapshot,
            )
        )


def validate_citation_target(session: Session, citation: CitationInput) -> None:
    if citation.document_id is not None and session.get(Document, citation.document_id) is None:
        raise ConversationServiceError("citation document not found")
    if (
        citation.document_version_id is not None
        and session.get(DocumentVersion, citation.document_version_id) is None
    ):
        raise ConversationServiceError("citation document version not found")


def normalize_optional(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None
