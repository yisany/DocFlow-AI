from collections.abc import Callable, Iterable

from docflow_worker.tasks import parse_document_task
from docflow_worker.tasks.indexing import submit_indexing_record_task
from sqlalchemy.orm import Session

from docflow_api.config import Settings, get_settings
from docflow_api.services.answer_generation import AnswerEvent, AnswerGenerationError

AnswerEventGenerator = Callable[[Session, str, str], Iterable[AnswerEvent]]


def get_enqueue_parse_job() -> Callable[[str], object]:
    return parse_document_task.delay


def get_enqueue_indexing_record() -> Callable[[str], object]:
    return submit_indexing_record_task.delay


def get_api_settings() -> Settings:
    return get_settings()


def get_answer_event_generator() -> AnswerEventGenerator:
    def not_configured_generator(
        session: Session,
        conversation_id: str,
        question: str,
    ) -> Iterable[AnswerEvent]:
        raise AnswerGenerationError("chat stream dependencies are not configured")

    return not_configured_generator
