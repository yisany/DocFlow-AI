import docflow_worker.tasks  # noqa: F401
from docflow_worker.celery_app import celery_app


def test_worker_registers_parse_and_indexing_tasks() -> None:
    assert "docflow.parse_document" in celery_app.tasks
    assert "docflow.submit_indexing_record" in celery_app.tasks
    assert "docflow.sync_indexing_record" in celery_app.tasks
    assert "docflow.retry_indexing_record" in celery_app.tasks
    assert "docflow.replace_document_version_indexing" in celery_app.tasks
