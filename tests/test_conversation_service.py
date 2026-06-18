import pytest
from docflow_api.db import Base, Document, DocumentVersion
from docflow_api.services.conversations import (
    CitationInput,
    ConversationServiceError,
    append_user_message,
    complete_assistant_message,
    create_assistant_message,
    create_conversation,
    fail_assistant_message,
    list_conversations,
    list_messages,
    save_message_citations,
)
from docflow_shared import MessageStatus
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


def test_create_conversation_and_list_history() -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        conversation = create_conversation(
            session,
            title=" Audit prep ",
            ragflow_dataset_id=" dataset-1 ",
        )
        append_user_message(
            session,
            conversation_id=conversation.id,
            content="How do I prepare an audit?",
        )
        assistant = create_assistant_message(session, conversation_id=conversation.id)
        completed = complete_assistant_message(
            session,
            message_id=assistant.id,
            content="Collect evidence and assign owners.",
        )
        messages = list_messages(session, conversation.id)
        conversations, total = list_conversations(session)

        assert total == 1
        assert conversations[0].id == conversation.id
        assert conversation.title == "Audit prep"
        assert conversation.ragflow_dataset_id == "dataset-1"
        assert completed.status == MessageStatus.COMPLETED
        assert messages is not None
        assert [message.role for message in messages] == ["user", "assistant"]


def test_save_citations_for_assistant_message() -> None:
    session_factory = create_session_factory()
    version_id = seed_document_version(session_factory)

    with session_factory() as session:
        version = session.get(DocumentVersion, version_id)
        assert version is not None
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")
        assistant = create_assistant_message(session, conversation_id=conversation.id)
        citations = save_message_citations(
            session,
            message_id=assistant.id,
            citations=[
                CitationInput(
                    document_id=version.document_id,
                    document_version_id=version.id,
                    document_title="Manual",
                    section_title="Audit",
                    chunk_id="chunk-1",
                    excerpt="Audit evidence",
                    rank=1,
                    source_snapshot={"score": 0.9},
                )
            ],
        )

        assert len(citations) == 1
        assert citations[0].document_id == version.document_id
        assert citations[0].source_snapshot == {"score": 0.9}


def test_fail_assistant_message_records_sanitized_error() -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")
        assistant = create_assistant_message(session, conversation_id=conversation.id)
        failed = fail_assistant_message(
            session,
            message_id=assistant.id,
            error_message="x" * 600,
        )

        assert failed.status == MessageStatus.FAILED
        assert failed.error_message == "x" * 500


def test_create_conversation_rejects_missing_dataset() -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        with pytest.raises(ConversationServiceError, match="dataset id is required"):
            create_conversation(session, ragflow_dataset_id=" ")


def test_append_message_rejects_missing_conversation() -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        with pytest.raises(ConversationServiceError, match="conversation not found"):
            append_user_message(session, conversation_id="missing", content="Question")


def test_complete_rejects_user_message() -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")
        user_message = append_user_message(
            session,
            conversation_id=conversation.id,
            content="Question",
        )

        with pytest.raises(ConversationServiceError, match="only assistant"):
            complete_assistant_message(
                session,
                message_id=user_message.id,
                content="Answer",
            )


def test_save_citation_rejects_missing_document() -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        conversation = create_conversation(session, ragflow_dataset_id="dataset-1")
        assistant = create_assistant_message(session, conversation_id=conversation.id)

        with pytest.raises(ConversationServiceError, match="citation document not found"):
            save_message_citations(
                session,
                message_id=assistant.id,
                citations=[CitationInput(document_id="missing")],
            )


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def seed_document_version(session_factory: sessionmaker[Session]) -> str:
    with session_factory() as session:
        document = Document(title="Manual")
        version = DocumentVersion(
            version_number=1,
            original_filename="manual.docx",
            storage_key="documents/manual.docx",
            file_size_bytes=100,
        )
        document.versions.append(version)
        session.add(document)
        session.commit()
        return version.id
