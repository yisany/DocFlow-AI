from http import HTTPStatus
from urllib.parse import quote

from docflow_storage import LocalFileStorage
from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from docflow_api.config import Settings
from docflow_api.db import DocumentVersion, IndexingRecord, ParseJob, get_db_session
from docflow_api.dependencies import (
    get_api_settings,
    get_enqueue_indexing_record,
    get_enqueue_indexing_sync,
    get_enqueue_parse_job,
)
from docflow_api.errors import bad_request, conflict, not_found, routing_bad_request
from docflow_api.schemas import (
    ArtifactResponse,
    DocumentDetailResponse,
    DocumentListItem,
    DocumentOneClickResponse,
    DocumentUploadResponse,
    DocumentVersionResponse,
    ErrorEnvelope,
    IndexingRecordResponse,
    PageResponse,
    ParseJobCreateRequest,
    ParseJobResponse,
)
from docflow_api.services.artifacts import (
    ArtifactServiceError,
    get_artifact,
    list_document_artifacts,
    read_artifact_bytes,
)
from docflow_api.services.documents import (
    DocumentServiceError,
    create_document_from_upload,
    delete_document,
    get_document,
    latest_version,
    list_documents,
    list_parse_jobs_for_document,
    promote_document_version,
)
from docflow_api.services.indexing_records import (
    EnqueueIndexingRecord,
    IndexingRecordDispatchError,
    IndexingRecordServiceError,
    create_indexing_request,
    list_indexing_records_for_version,
    require_default_dataset_id,
    retry_indexing_request,
)
from docflow_api.services.parse_jobs import (
    EnqueueParseJob,
    ParseJobDispatchError,
    ParseJobNotRetryableError,
    ParseJobRoutingError,
    create_parse_job,
    retry_parse_job,
    routing_overrides_for_request,
)

router = APIRouter(tags=["documents"])

ERROR_RESPONSES = {
    HTTPStatus.BAD_REQUEST: {"model": ErrorEnvelope},
    HTTPStatus.NOT_FOUND: {"model": ErrorEnvelope},
    HTTPStatus.CONFLICT: {"model": ErrorEnvelope},
}


@router.post(
    "/documents",
    response_model=DocumentUploadResponse,
    status_code=HTTPStatus.CREATED,
    responses=ERROR_RESPONSES,
)
async def upload_document(
    file: UploadFile = File(...),
    session: Session = Depends(get_db_session),
    settings: Settings = Depends(get_api_settings),
) -> DocumentUploadResponse:
    content = await file.read()
    try:
        document = create_document_from_upload(
            session,
            filename=file.filename,
            content=content,
            content_type=file.content_type,
            settings=settings,
        )
    except DocumentServiceError as exc:
        raise bad_request("invalid_upload", str(exc)) from exc
    return document_upload_response(document)


@router.get("/documents", response_model=PageResponse[DocumentListItem])
def get_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_db_session),
) -> PageResponse[DocumentListItem]:
    documents, total = list_documents(session, page=page, page_size=page_size)
    return PageResponse(
        items=[document_list_item(document) for document in documents],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post(
    "/documents/one-click",
    response_model=DocumentOneClickResponse,
    status_code=HTTPStatus.ACCEPTED,
    responses=ERROR_RESPONSES,
)
async def one_click_document_workflow(
    file: UploadFile = File(...),
    session: Session = Depends(get_db_session),
    settings: Settings = Depends(get_api_settings),
    enqueue_parse_job: EnqueueParseJob = Depends(get_enqueue_parse_job),
) -> DocumentOneClickResponse:
    content = await file.read()
    try:
        document = create_document_from_upload(
            session,
            filename=file.filename,
            content=content,
            content_type=file.content_type,
            settings=settings,
        )
        version = latest_version(document)
        if version is None:
            raise DocumentServiceError("document has no version")
        job = create_parse_job(session, version.id, enqueue_parse_job)
    except DocumentServiceError as exc:
        raise bad_request("invalid_upload", str(exc)) from exc
    except ParseJobDispatchError as exc:
        raise conflict("parse_job_dispatch_failed", str(exc)) from exc
    return DocumentOneClickResponse(
        document=document_upload_response(document),
        parse_job=parse_job_response(job),
        indexing_record=None,
    )


@router.get(
    "/documents/{document_id}",
    response_model=DocumentDetailResponse,
    responses=ERROR_RESPONSES,
)
def get_document_detail(
    document_id: str,
    session: Session = Depends(get_db_session),
) -> DocumentDetailResponse:
    document = get_document(session, document_id)
    if document is None:
        raise not_found("document_not_found", "document not found")
    return document_detail_response(document)


@router.delete(
    "/documents/{document_id}",
    status_code=HTTPStatus.NO_CONTENT,
    responses=ERROR_RESPONSES,
)
def delete_document_detail(
    document_id: str,
    session: Session = Depends(get_db_session),
) -> Response:
    document = delete_document(session, document_id)
    if document is None:
        raise not_found("document_not_found", "document not found")
    return Response(status_code=HTTPStatus.NO_CONTENT)


@router.post(
    "/documents/{document_id}/parse",
    response_model=ParseJobResponse,
    status_code=HTTPStatus.ACCEPTED,
    responses=ERROR_RESPONSES,
)
def create_document_parse_job(
    document_id: str,
    request: ParseJobCreateRequest | None = None,
    session: Session = Depends(get_db_session),
    enqueue_parse_job: EnqueueParseJob = Depends(get_enqueue_parse_job),
) -> ParseJobResponse:
    document = get_document(session, document_id)
    if document is None:
        raise not_found("document_not_found", "document not found")
    version = latest_version(document)
    if version is None:
        raise conflict("document_has_no_version", "document has no version")
    try:
        routing_overrides = routing_overrides_for_request(
            original_filename=version.original_filename,
            document_type=request.document_type if request else None,
            profile=request.profile if request else None,
            parser_id=request.parser_id if request else None,
        )
        job = create_parse_job(
            session,
            version.id,
            enqueue_parse_job,
            routing_overrides=routing_overrides,
        )
    except ParseJobRoutingError as exc:
        raise routing_bad_request("routing_override_invalid", str(exc)) from exc
    except ParseJobDispatchError as exc:
        raise conflict("parse_job_dispatch_failed", str(exc)) from exc
    return parse_job_response(job)


@router.get(
    "/documents/{document_id}/parse-jobs",
    response_model=list[ParseJobResponse],
    responses=ERROR_RESPONSES,
)
def get_document_parse_jobs(
    document_id: str,
    session: Session = Depends(get_db_session),
) -> list[ParseJobResponse]:
    jobs = list_parse_jobs_for_document(session, document_id)
    if jobs is None:
        raise not_found("document_not_found", "document not found")
    return [parse_job_response(job) for job in jobs]


@router.get(
    "/parse-jobs/{parse_job_id}",
    response_model=ParseJobResponse,
    responses=ERROR_RESPONSES,
)
def get_parse_job(
    parse_job_id: str,
    session: Session = Depends(get_db_session),
) -> ParseJobResponse:
    job = session.get(ParseJob, parse_job_id)
    if job is None:
        raise not_found("parse_job_not_found", "parse job not found")
    return parse_job_response(job)


@router.get("/document-versions/{document_version_id}/download", responses=ERROR_RESPONSES)
def download_document_version(
    document_version_id: str,
    session: Session = Depends(get_db_session),
    settings: Settings = Depends(get_api_settings),
) -> Response:
    version = session.get(DocumentVersion, document_version_id)
    if version is None:
        raise not_found("document_version_not_found", "document version not found")
    try:
        content = LocalFileStorage(settings.storage_root).read_bytes(version.storage_key)
    except FileNotFoundError as exc:
        raise not_found(
            "document_version_file_not_found",
            "document version file not found",
        ) from exc
    return Response(
        content=content,
        media_type=version.content_type or "application/octet-stream",
        headers={
            "Content-Disposition": build_attachment_content_disposition(version.original_filename)
        },
    )


@router.post(
    "/document-versions/{document_version_id}/set-current",
    response_model=DocumentVersionResponse,
    responses=ERROR_RESPONSES,
)
def set_current_document_version(
    document_version_id: str,
    session: Session = Depends(get_db_session),
) -> DocumentVersionResponse:
    version = promote_document_version(session, document_version_id)
    if version is None:
        raise not_found("document_version_not_found", "document version not found")
    return document_version_response(version)


@router.post(
    "/parse-jobs/{parse_job_id}/retry",
    response_model=ParseJobResponse,
    responses=ERROR_RESPONSES,
)
def retry_document_parse_job(
    parse_job_id: str,
    session: Session = Depends(get_db_session),
    enqueue_parse_job: EnqueueParseJob = Depends(get_enqueue_parse_job),
) -> ParseJobResponse:
    try:
        job = retry_parse_job(session, parse_job_id, enqueue_parse_job)
    except ParseJobNotRetryableError as exc:
        raise conflict("parse_job_not_retryable", str(exc)) from exc
    except ParseJobDispatchError as exc:
        raise conflict("parse_job_dispatch_failed", str(exc)) from exc
    return parse_job_response(job)


@router.post(
    "/document-versions/{document_version_id}/indexing",
    response_model=IndexingRecordResponse,
    status_code=HTTPStatus.ACCEPTED,
    responses=ERROR_RESPONSES,
)
def create_document_version_indexing(
    document_version_id: str,
    session: Session = Depends(get_db_session),
    settings: Settings = Depends(get_api_settings),
    enqueue_indexing_record: EnqueueIndexingRecord = Depends(get_enqueue_indexing_record),
) -> IndexingRecordResponse:
    if session.get(DocumentVersion, document_version_id) is None:
        raise not_found("document_version_not_found", "document version not found")
    try:
        record = create_indexing_request(
            session,
            document_version_id=document_version_id,
            ragflow_dataset_id=require_default_dataset_id(settings),
            enqueue_indexing_record=enqueue_indexing_record,
        )
    except IndexingRecordDispatchError as exc:
        raise conflict("indexing_dispatch_failed", str(exc)) from exc
    except IndexingRecordServiceError as exc:
        raise conflict("indexing_request_invalid", str(exc)) from exc
    return indexing_record_response(record)


@router.get(
    "/document-versions/{document_version_id}/indexing",
    response_model=list[IndexingRecordResponse],
    responses=ERROR_RESPONSES,
)
def get_document_version_indexing_records(
    document_version_id: str,
    session: Session = Depends(get_db_session),
) -> list[IndexingRecordResponse]:
    if session.get(DocumentVersion, document_version_id) is None:
        raise not_found("document_version_not_found", "document version not found")
    return [
        indexing_record_response(record)
        for record in list_indexing_records_for_version(session, document_version_id)
    ]


@router.post(
    "/indexing-records/{indexing_record_id}/retry",
    response_model=IndexingRecordResponse,
    status_code=HTTPStatus.ACCEPTED,
    responses=ERROR_RESPONSES,
)
def retry_document_version_indexing(
    indexing_record_id: str,
    session: Session = Depends(get_db_session),
    enqueue_indexing_record: EnqueueIndexingRecord = Depends(get_enqueue_indexing_record),
) -> IndexingRecordResponse:
    try:
        record = retry_indexing_request(
            session,
            indexing_record_id=indexing_record_id,
            enqueue_indexing_record=enqueue_indexing_record,
        )
    except IndexingRecordDispatchError as exc:
        raise conflict("indexing_dispatch_failed", str(exc)) from exc
    except IndexingRecordServiceError as exc:
        raise conflict("indexing_record_not_retryable", str(exc)) from exc
    return indexing_record_response(record)


@router.post(
    "/indexing-records/{indexing_record_id}/sync",
    response_model=IndexingRecordResponse,
    status_code=HTTPStatus.ACCEPTED,
    responses=ERROR_RESPONSES,
)
def sync_document_version_indexing(
    indexing_record_id: str,
    session: Session = Depends(get_db_session),
    enqueue_indexing_sync=Depends(get_enqueue_indexing_sync),
) -> IndexingRecordResponse:
    record = session.get(IndexingRecord, indexing_record_id)
    if record is None:
        raise not_found("indexing_record_not_found", "indexing record not found")
    try:
        enqueue_indexing_sync(record.id)
    except Exception as exc:
        raise conflict("indexing_sync_dispatch_failed", str(exc)) from exc
    return indexing_record_response(record)


@router.get(
    "/documents/{document_id}/artifacts",
    response_model=list[ArtifactResponse],
    responses=ERROR_RESPONSES,
)
def get_document_artifacts(
    document_id: str,
    session: Session = Depends(get_db_session),
) -> list[ArtifactResponse]:
    artifacts = list_document_artifacts(session, document_id)
    if artifacts is None:
        raise not_found("document_not_found", "document not found")
    return [artifact_response(artifact) for artifact in artifacts]


@router.get("/artifacts/{artifact_id}/download", responses=ERROR_RESPONSES)
def download_artifact(
    artifact_id: str,
    session: Session = Depends(get_db_session),
    settings: Settings = Depends(get_api_settings),
) -> Response:
    artifact = get_artifact(session, artifact_id)
    if artifact is None:
        raise not_found("artifact_not_found", "artifact not found")
    try:
        content = read_artifact_bytes(artifact, settings)
    except FileNotFoundError as exc:
        raise not_found("artifact_file_not_found", "artifact file not found") from exc
    except ArtifactServiceError as exc:
        raise bad_request("artifact_storage_error", str(exc)) from exc
    return Response(
        content=content,
        media_type=artifact.content_type or "application/octet-stream",
        headers={"Content-Disposition": build_attachment_content_disposition(artifact.filename)},
    )


def build_attachment_content_disposition(filename: str) -> str:
    ascii_filename = filename.encode("ascii", "ignore").decode("ascii").strip()
    if not ascii_filename:
        ascii_filename = "download"
    ascii_filename = ascii_filename.replace("\\", "\\\\").replace('"', '\\"')
    if ascii_filename == filename:
        return f'attachment; filename="{ascii_filename}"'
    return f"""attachment; filename="{ascii_filename}"; filename*=UTF-8''{quote(filename)}"""


def document_upload_response(document) -> DocumentUploadResponse:
    version = latest_version(document)
    if version is None:
        raise RuntimeError("uploaded document must have a version")
    return DocumentUploadResponse(
        id=document.id,
        title=document.title,
        status=document.status,
        latest_version=document_version_response(version),
        created_at=document.created_at,
    )


def document_list_item(document) -> DocumentListItem:
    version = latest_version(document)
    return DocumentListItem(
        id=document.id,
        title=document.title,
        status=document.status,
        latest_version=document_version_response(version) if version else None,
        created_at=document.created_at,
        updated_at=document.updated_at,
    )


def document_detail_response(document) -> DocumentDetailResponse:
    return DocumentDetailResponse(
        **document_list_item(document).model_dump(),
        versions=[document_version_response(version) for version in document.versions],
    )


def document_version_response(version):
    return {
        "id": version.id,
        "version_number": version.version_number,
        "original_filename": version.original_filename,
        "file_size_bytes": version.file_size_bytes,
        "content_type": version.content_type,
        "created_at": version.created_at,
    }


def parse_job_response(job: ParseJob) -> ParseJobResponse:
    return ParseJobResponse(
        id=job.id,
        document_version_id=job.document_version_id,
        status=job.status,
        progress_percent=job.progress_percent,
        error_message=job.error_message,
        routing_snapshot=job.routing_snapshot,
        quality_report=job.quality_report,
        pipeline_error=job.pipeline_error,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


def indexing_record_response(record: IndexingRecord) -> IndexingRecordResponse:
    return IndexingRecordResponse(
        id=record.id,
        document_version_id=record.document_version_id,
        status=record.status,
        ragflow_dataset_id=record.ragflow_dataset_id,
        ragflow_document_id=record.ragflow_document_id,
        external_status=record.external_status,
        error_message=record.error_message,
        retry_count=record.retry_count,
        is_current=record.is_current,
        replaced_by_record_id=record.replaced_by_record_id,
        created_at=record.created_at,
        updated_at=record.updated_at,
    )


def artifact_response(artifact) -> ArtifactResponse:
    return ArtifactResponse(
        id=artifact.id,
        parse_job_id=artifact.parse_job_id,
        artifact_kind=artifact.artifact_kind,
        filename=artifact.filename,
        file_size_bytes=artifact.file_size_bytes,
        content_type=artifact.content_type,
        created_at=artifact.created_at,
    )
