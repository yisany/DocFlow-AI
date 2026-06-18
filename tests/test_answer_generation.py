import pytest
from docflow_api.db import Base, Message
from docflow_api.services.answer_generation import (
    MAX_CONTEXT_CHARS,
    StaticLlmClient,
    generate_answer_events,
)
from docflow_api.services.conversations import CitationInput, create_conversation
from docflow_api.services.llm import LlmServiceError
from docflow_api.services.retrieval import RetrievalContext, RetrievalResult, RetrievalServiceError
from docflow_shared import MessageRole, MessageStatus
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker


def test_generate_answer_success_persists_messages_and_citations() -> None:
    session_factory = create_session_factory()
    llm = StaticLlmClient(["Collect ", "evidence."])

    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")

        events = list(
            generate_answer_events(
                session,
                conversation_id=conversation.id,
                question="How should audits be prepared?",
                llm_client=llm,
                retrieve_contexts=successful_retrieve,
            )
        )

        messages = list(session.scalars(select(Message).order_by(Message.created_at, Message.id)))

        assert [event.type for event in events] == [
            "started",
            "delta",
            "delta",
            "citations",
            "completed",
        ]
        assert [message.role for message in messages] == [MessageRole.USER, MessageRole.ASSISTANT]
        assert messages[0].content == "How should audits be prepared?"
        assert messages[1].content == "Collect evidence."
        assert messages[1].status == MessageStatus.COMPLETED
        assert messages[1].citations[0].document_title == "manual.md"
        assert messages[1].citations[0].source_snapshot == {"score": 0.9}
        assert "Audit evidence" in llm.requests[0][0].content


def test_generate_answer_with_empty_context_still_completes() -> None:
    session_factory = create_session_factory()
    llm = StaticLlmClient(["No relevant context was found."])

    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")

        events = list(
            generate_answer_events(
                session,
                conversation_id=conversation.id,
                question="Unknown question",
                llm_client=llm,
                retrieve_contexts=lambda **_: RetrievalResult(contexts=[], total=0),
            )
        )

        assistant = session.scalars(
            select(Message).where(Message.role == MessageRole.ASSISTANT)
        ).one()

        assert [event.type for event in events] == ["started", "delta", "completed"]
        assert assistant.status == MessageStatus.COMPLETED
        assert assistant.citations == []
        assert "context is empty" in llm.requests[0][0].content


def test_generate_answer_marks_assistant_failed_when_retrieval_fails() -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")

        events = list(
            generate_answer_events(
                session,
                conversation_id=conversation.id,
                question="Question",
                llm_client=StaticLlmClient(["unused"]),
                retrieve_contexts=failing_retrieve,
            )
        )

        assistant = session.scalars(
            select(Message).where(Message.role == MessageRole.ASSISTANT)
        ).one()

        assert [event.type for event in events] == ["started", "error"]
        assert assistant.status == MessageStatus.FAILED
        assert assistant.error_message == "retrieval unavailable"


def test_generate_answer_marks_assistant_failed_when_model_fails() -> None:
    session_factory = create_session_factory()
    llm = StaticLlmClient([], error=LlmServiceError("model unavailable"))

    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")

        events = list(
            generate_answer_events(
                session,
                conversation_id=conversation.id,
                question="Question",
                llm_client=llm,
                retrieve_contexts=successful_retrieve,
            )
        )

        assistant = session.scalars(
            select(Message).where(Message.role == MessageRole.ASSISTANT)
        ).one()

        assert [event.type for event in events] == ["started", "error"]
        assert assistant.status == MessageStatus.FAILED
        assert assistant.error_message == "model unavailable"


def test_generate_answer_trims_context_before_prompt() -> None:
    session_factory = create_session_factory()
    long_text = "x" * (MAX_CONTEXT_CHARS + 500)
    llm = StaticLlmClient(["Answer"])

    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")

        list(
            generate_answer_events(
                session,
                conversation_id=conversation.id,
                question="Question",
                llm_client=llm,
                retrieve_contexts=lambda **_: RetrievalResult(
                    contexts=[
                        RetrievalContext(
                            text=long_text,
                            citation=CitationInput(excerpt=long_text, rank=1),
                            score=None,
                            rank=1,
                        )
                    ],
                    total=1,
                ),
            )
        )

        assert len(llm.requests[0][0].content) < len(long_text) + 300


def test_generate_answer_rejects_missing_conversation() -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        with pytest.raises(Exception, match="conversation not found"):
            list(
                generate_answer_events(
                    session,
                    conversation_id="missing",
                    question="Question",
                    llm_client=StaticLlmClient(["Answer"]),
                    retrieve_contexts=successful_retrieve,
                )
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


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)
