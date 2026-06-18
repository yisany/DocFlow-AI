import json

from docflow_api.schemas.chat import chat_sse_events_from_answer_event, serialize_sse_event
from docflow_api.services.answer_generation import AnswerEvent
from docflow_api.services.conversations import CitationInput


def test_answer_events_map_to_sse_contract() -> None:
    answer_events = [
        AnswerEvent(type="started", message_id="msg-1"),
        AnswerEvent(type="delta", message_id="msg-1", content="Hello"),
        AnswerEvent(
            type="citations",
            message_id="msg-1",
            citations=[
                CitationInput(
                    document_title="manual.md",
                    section_title="Audit",
                    chunk_id="chunk-1",
                    excerpt="Evidence",
                    rank=1,
                    source_snapshot={"score": 0.9},
                )
            ],
        ),
        AnswerEvent(type="completed", message_id="msg-1", content="Hello"),
        AnswerEvent(type="error", message_id="msg-2", error_message="failed"),
    ]

    events = [
        sse_event
        for answer_event in answer_events
        for sse_event in chat_sse_events_from_answer_event("conv-1", answer_event)
    ]

    assert [event.event_type for event in events] == [
        "start",
        "delta",
        "citation",
        "done",
        "error",
    ]
    assert all(event.conversation_id == "conv-1" for event in events)
    assert events[1].delta == "Hello"
    assert events[2].citation is not None
    assert events[2].citation.document_title == "manual.md"
    assert events[3].answer == "Hello"
    assert events[4].error_message == "failed"


def test_serialize_sse_event_outputs_event_and_json_data() -> None:
    event = chat_sse_events_from_answer_event(
        "conv-1",
        AnswerEvent(type="delta", message_id="msg-1", content="Hello"),
    )[0]

    serialized = serialize_sse_event(event)
    lines = serialized.strip().splitlines()

    assert lines[0] == "event: delta"
    assert lines[1].startswith("data: ")
    assert json.loads(lines[1].removeprefix("data: "))["delta"] == "Hello"


def test_error_message_is_sanitized_to_stable_limit() -> None:
    event = chat_sse_events_from_answer_event(
        "conv-1",
        AnswerEvent(type="error", message_id="msg-1", error_message="x" * 600),
    )[0]

    assert event.error_message == "x" * 500
