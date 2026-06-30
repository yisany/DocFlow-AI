from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, Field


class ErrorBody(BaseModel):
    code: str
    message: str
    stage: str | None = None
    retryable: bool | None = None
    user_action: str | None = None


class ErrorEnvelope(BaseModel):
    error: ErrorBody


T = TypeVar("T")


class PageResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int = Field(ge=1)
    page_size: int = Field(ge=1, le=100)


class DocumentVersionResponse(BaseModel):
    id: str
    version_number: int
    original_filename: str
    file_size_bytes: int
    content_type: str | None = None
    created_at: datetime


class DocumentUploadResponse(BaseModel):
    id: str
    title: str
    status: str
    latest_version: DocumentVersionResponse
    created_at: datetime


class DocumentListItem(BaseModel):
    id: str
    title: str
    status: str
    latest_version: DocumentVersionResponse | None = None
    created_at: datetime
    updated_at: datetime


class DocumentDetailResponse(DocumentListItem):
    versions: list[DocumentVersionResponse]


class ParseJobResponse(BaseModel):
    id: str
    document_version_id: str
    status: str
    progress_percent: int
    error_message: str | None = None
    routing_snapshot: dict | None = None
    quality_report: dict | None = None
    pipeline_error: dict | None = None
    created_at: datetime
    updated_at: datetime


class ParseJobCreateRequest(BaseModel):
    document_type: str | None = None
    profile: str | None = None
    parser_id: str | None = None


class IndexingRecordResponse(BaseModel):
    id: str
    document_version_id: str
    status: str
    ragflow_dataset_id: str
    ragflow_document_id: str | None = None
    external_status: str | None = None
    error_message: str | None = None
    retry_count: int
    is_current: bool
    replaced_by_record_id: str | None = None
    created_at: datetime
    updated_at: datetime


class DocumentOneClickResponse(BaseModel):
    document: DocumentUploadResponse
    parse_job: ParseJobResponse
    indexing_record: IndexingRecordResponse | None = None


class ArtifactResponse(BaseModel):
    id: str
    parse_job_id: str
    artifact_kind: str
    filename: str
    file_size_bytes: int
    content_type: str | None = None
    created_at: datetime
