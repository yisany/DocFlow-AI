from collections.abc import Callable

from docflow_worker.tasks import parse_document_task
from docflow_worker.tasks.indexing import submit_indexing_record_task

from docflow_api.config import Settings, get_settings


def get_enqueue_parse_job() -> Callable[[str], object]:
    return parse_document_task.delay


def get_enqueue_indexing_record() -> Callable[[str], object]:
    return submit_indexing_record_task.delay


def get_api_settings() -> Settings:
    return get_settings()
