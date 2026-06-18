import json
from pathlib import Path

from api_test_utils import clear_overrides, make_api_client
from docflow_api.db import Message
from docflow_api.dependencies import get_answer_event_generator
from docflow_api.services.answer_generation import StaticLlmClient, generate_answer_events
from docflow_api.services.conversations import CitationInput, create_conversation
from docflow_api.services.llm import LlmServiceError
from docflow_api.services.retrieval import RetrievalContext, RetrievalResult, RetrievalServiceError
from docflow_shared import MessageRole, MessageStatus
from sqlalchemy import select


def test_chat_stream_api_returns_sse_and_persists_success(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")
    override_answer_generator(successful_answer_generator)

    try:
        response = client.post(
            f"/api/conversations/{conversation.id}/chat/stream",
            json={"question": "How should audits be prepared?"},
        )
    finally:
        clear_overrides()

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    events = parse_sse(response.text)
    assert [event["event"] for event in events] == [
        "start",
        "delta",
        "delta",
        "citation",
        "done",
    ]
    assert events[1]["data"]["delta"] == "Collect "
    assert events[3]["data"]["citation"]["document_title"] == "manual.md"

    with session_factory() as session:
        messages = list(session.scalars(select(Message).order_by(Message.created_at, Message.id)))
        assert [message.role for message in messages] == [MessageRole.USER, MessageRole.ASSISTANT]
        assert messages[1].status == MessageStatus.COMPLETED
        assert messages[1].content == "Collect evidence."
        assert messages[1].citations[0].document_title == "manual.md"


def test_chat_stream_api_returns_error_event_and_failed_message(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")
    override_answer_generator(retrieval_failure_answer_generator)

    try:
        response = client.post(
            f"/api/conversations/{conversation.id}/chat/stream",
            json={"question": "Question"},
        )
    finally:
        clear_overrides()

    assert response.status_code == 200
    events = parse_sse(response.text)
    assert [event["event"] for event in events] == ["start", "error"]
    assert events[1]["data"]["error_message"] == "retrieval unavailable"

    with session_factory() as session:
        assistant = session.scalars(
            select(Message).where(Message.role == MessageRole.ASSISTANT)
        ).one()
        assert assistant.status == MessageStatus.FAILED
        assert assistant.error_message == "retrieval unavailable"


def test_chat_stream_api_handles_model_failure(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")
    override_answer_generator(model_failure_answer_generator)

    try:
        response = client.post(
            f"/api/conversations/{conversation.id}/chat/stream",
            json={"question": "Question"},
        )
    finally:
        clear_overrides()

    events = parse_sse(response.text)
    assert [event["event"] for event in events] == ["start", "error"]
    assert events[1]["data"]["error_message"] == "model unavailable"


def test_chat_stream_api_returns_404_for_missing_conversation(tmp_path: Path) -> None:
    client, _, _ = make_api_client(tmp_path)
    override_answer_generator(successful_answer_generator)

    try:
        response = client.post(
            "/api/conversations/missing/chat/stream",
            json={"question": "Question"},
        )
    finally:
        clear_overrides()

    assert response.status_code == 404
    assert response.json()["detail"]["error"]["code"] == "conversation_not_found"


def test_chat_stream_api_returns_validation_error_for_empty_question(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")

    try:
        response = client.post(
            f"/api/conversations/{conversation.id}/chat/stream",
            json={"question": ""},
        )
    finally:
        clear_overrides()

    assert response.status_code == 422


def test_chat_stream_api_converts_unconfigured_generator_to_error_event(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")

    try:
        response = client.post(
            f"/api/conversations/{conversation.id}/chat/stream",
            json={"question": "Question"},
        )
    finally:
        clear_overrides()

    events = parse_sse(response.text)
    assert [event["event"] for event in events] == ["error"]
    assert events[0]["data"]["error_message"] == "chat stream dependencies are not configured"


def override_answer_generator(generator) -> None:
    from docflow_api.main import app

    app.dependency_overrides[get_answer_event_generator] = lambda: generator


def successful_answer_generator(session, conversation_id: str, question: str):
    return generate_answer_events(
        session,
        conversation_id=conversation_id,
        question=question,
        llm_client=StaticLlmClient(["Collect ", "evidence."]),
        retrieve_contexts=successful_retrieve,
    )


def retrieval_failure_answer_generator(session, conversation_id: str, question: str):
    return generate_answer_events(
        session,
        conversation_id=conversation_id,
        question=question,
        llm_client=StaticLlmClient(["unused"]),
        retrieve_contexts=failing_retrieve,
    )


def model_failure_answer_generator(session, conversation_id: str, question: str):
    return generate_answer_events(
        session,
        conversation_id=conversation_id,
        question=question,
        llm_client=StaticLlmClient([], error=LlmServiceError("model unavailable")),
        retrieve_contexts=successful_retrieve,
    )


def successful_retrieve(**_) -> RetrievalResult:
    return RetrievalResult(
        contexts=[
            RetrievalContext(
                text="Audit evidence",
                citation=CitationInput(
                    document_title="manual.md",
                    section_title="Audit",
                    chunk_id="chunk-1",
                    excerpt="Audit evidence",
                    rank=1,
                    source_snapshot={"score": 0.9},
                ),
                score=0.9,
                rank=1,
            )
        ],
        total=1,
    )


def failing_retrieve(**_) -> RetrievalResult:
    raise RetrievalServiceError("retrieval unavailable")


def parse_sse(text: str) -> list[dict]:
    events = []
    for block in text.strip().split("\n\n"):
        lines = block.splitlines()
        if not lines:
            continue
        event_name = lines[0].removeprefix("event: ")
        data = json.loads(lines[1].removeprefix("data: "))
        events.append({"event": event_name, "data": data})
    return events
