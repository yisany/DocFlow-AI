from http import HTTPStatus

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from docflow_api.config import Settings
from docflow_api.db import Conversation, Message, MessageCitation, get_db_session
from docflow_api.dependencies import get_api_settings
from docflow_api.errors import bad_request, not_found
from docflow_api.schemas import (
    ConversationCreateRequest,
    ConversationDetailResponse,
    ConversationResponse,
    ErrorEnvelope,
    MessageCitationResponse,
    MessageResponse,
    PageResponse,
)
from docflow_api.services.conversations import (
    ConversationServiceError,
    create_conversation,
    get_conversation,
    list_conversations,
    list_messages,
)
from docflow_api.services.indexing_records import (
    IndexingRecordServiceError,
    require_default_dataset_id,
)

router = APIRouter(tags=["conversations"])

ERROR_RESPONSES = {
    HTTPStatus.BAD_REQUEST: {"model": ErrorEnvelope},
    HTTPStatus.NOT_FOUND: {"model": ErrorEnvelope},
}


@router.post(
    "/conversations",
    response_model=ConversationResponse,
    status_code=HTTPStatus.CREATED,
    responses=ERROR_RESPONSES,
)
def create_conversation_api(
    request: ConversationCreateRequest,
    session: Session = Depends(get_db_session),
    settings: Settings = Depends(get_api_settings),
) -> ConversationResponse:
    try:
        conversation = create_conversation(
            session,
            title=request.title,
            ragflow_dataset_id=request.ragflow_dataset_id or require_default_dataset_id(settings),
        )
    except (ConversationServiceError, IndexingRecordServiceError) as exc:
        raise bad_request("conversation_invalid", str(exc)) from exc
    return conversation_response(conversation)


@router.get("/conversations", response_model=PageResponse[ConversationResponse])
def get_conversations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_db_session),
) -> PageResponse[ConversationResponse]:
    conversations, total = list_conversations(session, page=page, page_size=page_size)
    return PageResponse(
        items=[conversation_response(conversation) for conversation in conversations],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/conversations/{conversation_id}",
    response_model=ConversationDetailResponse,
    responses=ERROR_RESPONSES,
)
def get_conversation_detail(
    conversation_id: str,
    session: Session = Depends(get_db_session),
) -> ConversationDetailResponse:
    conversation = get_conversation(session, conversation_id)
    if conversation is None:
        raise not_found("conversation_not_found", "conversation not found")
    return conversation_detail_response(conversation)


@router.get(
    "/conversations/{conversation_id}/messages",
    response_model=list[MessageResponse],
    responses=ERROR_RESPONSES,
)
def get_conversation_messages(
    conversation_id: str,
    session: Session = Depends(get_db_session),
) -> list[MessageResponse]:
    messages = list_messages(session, conversation_id)
    if messages is None:
        raise not_found("conversation_not_found", "conversation not found")
    return [message_response(message) for message in messages]


def conversation_response(conversation: Conversation) -> ConversationResponse:
    return ConversationResponse(
        id=conversation.id,
        title=conversation.title,
        ragflow_dataset_id=conversation.ragflow_dataset_id,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
    )


def conversation_detail_response(conversation: Conversation) -> ConversationDetailResponse:
    return ConversationDetailResponse(
        **conversation_response(conversation).model_dump(),
        messages=[message_response(message) for message in conversation.messages],
    )


def message_response(message: Message) -> MessageResponse:
    return MessageResponse(
        id=message.id,
        conversation_id=message.conversation_id,
        role=message.role,
        content=message.content,
        status=message.status,
        error_message=message.error_message,
        citations=[citation_response(citation) for citation in message.citations],
        created_at=message.created_at,
        updated_at=message.updated_at,
    )


def citation_response(citation: MessageCitation) -> MessageCitationResponse:
    return MessageCitationResponse(
        id=citation.id,
        message_id=citation.message_id,
        document_id=citation.document_id,
        document_version_id=citation.document_version_id,
        document_title=citation.document_title,
        section_title=citation.section_title,
        chunk_id=citation.chunk_id,
        excerpt=citation.excerpt,
        rank=citation.rank,
        source_snapshot=citation.source_snapshot,
        created_at=citation.created_at,
    )
