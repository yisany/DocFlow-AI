from http import HTTPStatus

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from docflow_api.db import Conversation, get_db_session
from docflow_api.dependencies import AnswerEventGenerator, get_answer_event_generator
from docflow_api.errors import not_found
from docflow_api.schemas import ChatRequest, ErrorEnvelope
from docflow_api.schemas.chat import chat_sse_events_from_answer_event, serialize_sse_event
from docflow_api.services.answer_generation import AnswerEvent, AnswerGenerationError

router = APIRouter(tags=["chat"])

ERROR_RESPONSES = {
    HTTPStatus.NOT_FOUND: {"model": ErrorEnvelope},
}


@router.post(
    "/conversations/{conversation_id}/chat/stream",
    responses=ERROR_RESPONSES,
)
def stream_chat_answer(
    conversation_id: str,
    request: ChatRequest,
    session: Session = Depends(get_db_session),
    answer_event_generator: AnswerEventGenerator = Depends(get_answer_event_generator),
) -> StreamingResponse:
    if session.get(Conversation, conversation_id) is None:
        raise not_found("conversation_not_found", "conversation not found")

    def event_stream():
        try:
            for answer_event in answer_event_generator(session, conversation_id, request.question):
                for sse_event in chat_sse_events_from_answer_event(conversation_id, answer_event):
                    yield serialize_sse_event(sse_event)
        except GeneratorExit:
            raise
        except AnswerGenerationError as exc:
            error_event = AnswerEvent(type="error", error_message=str(exc))
            for sse_event in chat_sse_events_from_answer_event(conversation_id, error_event):
                yield serialize_sse_event(sse_event)

    return StreamingResponse(event_stream(), media_type="text/event-stream")
