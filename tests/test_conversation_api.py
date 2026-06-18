from pathlib import Path

from api_test_utils import clear_overrides, make_api_client
from docflow_api.services.conversations import (
    CitationInput,
    append_user_message,
    complete_assistant_message,
    create_assistant_message,
    create_conversation,
)


def test_create_conversation_api_uses_default_dataset(tmp_path: Path) -> None:
    client, _, _ = make_api_client(tmp_path)
    try:
        response = client.post("/api/conversations", json={"title": "Audit prep"})
    finally:
        clear_overrides()

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Audit prep"
    assert body["ragflow_dataset_id"] == "dataset-1"
    assert "id" in body


def test_list_conversations_api_returns_page(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    with session_factory() as session:
        conversation = create_conversation(
            session,
            title="Audit prep",
            ragflow_dataset_id="dataset-1",
        )
    try:
        response = client.get("/api/conversations")
    finally:
        clear_overrides()

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["id"] == conversation.id


def test_get_conversation_detail_api_returns_history_and_citations(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")
        append_user_message(session, conversation_id=conversation.id, content="Question")
        assistant = create_assistant_message(session, conversation_id=conversation.id)
        complete_assistant_message(
            session,
            message_id=assistant.id,
            content="Answer",
            citations=[
                CitationInput(
                    document_title="Manual",
                    section_title="Audit",
                    chunk_id="chunk-1",
                    excerpt="Evidence",
                    rank=1,
                    source_snapshot={"score": 0.9},
                )
            ],
        )
    try:
        detail_response = client.get(f"/api/conversations/{conversation.id}")
        messages_response = client.get(f"/api/conversations/{conversation.id}/messages")
    finally:
        clear_overrides()

    assert detail_response.status_code == 200
    detail = detail_response.json()
    assert len(detail["messages"]) == 2
    assert detail["messages"][1]["citations"][0]["document_title"] == "Manual"

    assert messages_response.status_code == 200
    messages = messages_response.json()
    assert messages[0]["role"] == "user"
    assert messages[1]["status"] == "completed"


def test_conversation_api_returns_404_for_missing_conversation(tmp_path: Path) -> None:
    client, _, _ = make_api_client(tmp_path)
    try:
        response = client.get("/api/conversations/missing")
        messages_response = client.get("/api/conversations/missing/messages")
    finally:
        clear_overrides()

    assert response.status_code == 404
    assert response.json()["detail"]["error"]["code"] == "conversation_not_found"
    assert messages_response.status_code == 404
    assert messages_response.json()["detail"]["error"]["code"] == "conversation_not_found"
