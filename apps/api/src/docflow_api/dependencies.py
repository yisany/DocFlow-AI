from collections.abc import Callable, Iterable

from docflow_worker.tasks import parse_document_task
from docflow_worker.tasks.indexing import submit_indexing_record_task, sync_indexing_record_task
from fastapi import Depends
from ragflow_client import HttpxRagflowClient, RagflowClientError, RagflowSettings
from sqlalchemy.orm import Session

from docflow_api.config import Settings, get_settings
from docflow_api.services.answer_generation import (
    AnswerEvent,
    AnswerGenerationError,
    generate_answer_events,
)
from docflow_api.services.llm import OpenAICompatibleLlmClient, llm_settings_from_api_settings
from docflow_api.services.retrieval import retrieve_contexts

AnswerEventGenerator = Callable[[Session, str, str], Iterable[AnswerEvent]]


def get_enqueue_parse_job() -> Callable[[str], object]:
    return parse_document_task.delay


def get_enqueue_indexing_record() -> Callable[[str], object]:
    return submit_indexing_record_task.delay


def get_enqueue_indexing_sync() -> Callable[[str], object]:
    return sync_indexing_record_task.delay


def get_api_settings() -> Settings:
    return get_settings()


def get_answer_event_generator(
    settings: Settings = Depends(get_api_settings),
) -> AnswerEventGenerator:
    llm_settings = llm_settings_from_api_settings(settings)

    def configured_generator(
        session: Session,
        conversation_id: str,
        question: str,
    ) -> Iterable[AnswerEvent]:
        try:
            ragflow_client = HttpxRagflowClient(RagflowSettings())
            llm_client = OpenAICompatibleLlmClient(llm_settings)
        except (RagflowClientError, ValueError, AnswerGenerationError) as exc:
            raise AnswerGenerationError(str(exc)) from exc
        except Exception as exc:  # pragma: no cover - defensive boundary
            raise AnswerGenerationError(
                f"chat stream dependencies are not configured: {exc}"
            ) from exc

        try:
            yield from generate_answer_events(
                session,
                conversation_id=conversation_id,
                question=question,
                llm_client=llm_client,
                retrieve_contexts=lambda **kwargs: retrieve_contexts(ragflow_client, **kwargs),
            )
        finally:
            ragflow_client.close()

    return configured_generator
