from pathlib import Path
from typing import Any

from ragflow_client.config import RagflowSettings
from ragflow_client.errors import (
    RagflowAuthError,
    RagflowConfigError,
    RagflowRequestError,
    RagflowResponseError,
    RagflowServerError,
)
from ragflow_client.models import (
    DatasetListResponse,
    DatasetResponse,
    DocumentListResponse,
    DocumentResponse,
    RetrievalHit,
    RetrievalRequest,
    RetrievalResponse,
)
from ragflow_client.protocol import HttpTransport
from ragflow_client.transport import HttpxTransport


class HttpxRagflowClient:
    def __init__(self, settings: RagflowSettings, transport: HttpTransport | None = None) -> None:
        if not settings.configured:
            raise RagflowConfigError("RAGFlow not configured: base_url and api_key are required")

        self.settings = settings
        self.transport = transport or HttpxTransport(
            base_url=settings.base_url,
            api_key=settings.api_key,
            timeout=settings.timeout,
        )

    def create_dataset(
        self,
        name: str,
        chunk_method: str = "naive",
        embedding_model: str = "BAAI/bge-large-zh-v1.5",
        **kwargs: Any,
    ) -> DatasetResponse:
        payload = {
            "name": name,
            "chunk_method": chunk_method,
            "embedding_model": embedding_model,
            **kwargs,
        }
        status, body = self.transport.request("POST", "/api/v1/datasets", json=payload)
        return _dataset_from_dict(self._handle_object_response(status, body))

    def list_datasets(self, page: int = 1, page_size: int = 30) -> DatasetListResponse:
        status, body = self.transport.request(
            "GET",
            f"/api/v1/datasets?page={page}&page_size={page_size}",
        )
        data = self._handle_object_response(status, body)
        return DatasetListResponse(
            datasets=tuple(_dataset_from_dict(item) for item in data.get("datasets", ())),
            total=int(data.get("total", 0)),
        )

    def get_dataset(self, dataset_id: str) -> DatasetResponse:
        status, body = self.transport.request("GET", f"/api/v1/datasets/{dataset_id}")
        return _dataset_from_dict(self._handle_object_response(status, body))

    def delete_dataset(self, dataset_id: str) -> None:
        status, body = self.transport.request("DELETE", f"/api/v1/datasets/{dataset_id}")
        self._handle_object_response(status, body)

    def upload_document(self, dataset_id: str, file_path: Path, **kwargs: Any) -> DocumentResponse:
        with file_path.open("rb") as file_obj:
            files: dict[str, Any] = {
                "file": (file_path.name, file_obj, "application/octet-stream"),
                **kwargs,
            }
            status, body = self.transport.request(
                "POST",
                f"/api/v1/datasets/{dataset_id}/documents",
                files=files,
                timeout=self.settings.upload_timeout,
            )

        return _document_from_dict(self._handle_document_upload_response(status, body))

    def get_document(self, dataset_id: str, document_id: str) -> DocumentResponse:
        status, body = self.transport.request(
            "GET",
            f"/api/v1/datasets/{dataset_id}/documents?id={document_id}",
        )
        data = self._handle_object_response(status, body)
        return _document_from_docs_response(data)

    def list_documents(
        self,
        dataset_id: str,
        page: int = 1,
        page_size: int = 30,
    ) -> DocumentListResponse:
        status, body = self.transport.request(
            "GET",
            f"/api/v1/datasets/{dataset_id}/documents?page={page}&page_size={page_size}",
        )
        data = self._handle_object_response(status, body)
        documents = data.get("documents", data.get("docs", ()))
        return DocumentListResponse(
            documents=tuple(_document_from_dict(item) for item in documents),
            total=int(data.get("total", data.get("total_datasets", 0))),
        )

    def delete_document(self, document_id: str) -> None:
        status, body = self.transport.request("DELETE", f"/api/v1/documents/{document_id}")
        self._handle_object_response(status, body)

    def start_parsing(self, dataset_id: str, document_ids: list[str]) -> None:
        status, body = self.transport.request(
            "POST",
            f"/api/v1/datasets/{dataset_id}/chunks",
            json={"document_ids": document_ids},
        )
        self._handle_object_response(status, body)

    def stop_parsing(self, dataset_id: str, document_ids: list[str]) -> None:
        status, body = self.transport.request(
            "DELETE",
            f"/api/v1/datasets/{dataset_id}/chunks",
            json={"document_ids": document_ids},
        )
        self._handle_object_response(status, body)

    def retrieve(self, request: RetrievalRequest) -> RetrievalResponse:
        payload: dict[str, Any] = {
            "question": request.question,
            "dataset_ids": list(request.dataset_ids),
            "top_k": request.top_k,
        }
        if request.document_ids:
            payload["document_ids"] = list(request.document_ids)
        if request.similarity_threshold is not None:
            payload["similarity_threshold"] = request.similarity_threshold
        if request.vector_similarity_weight is not None:
            payload["vector_similarity_weight"] = request.vector_similarity_weight

        status, body = self.transport.request("POST", "/api/v1/retrieval", json=payload)
        return _retrieval_response_from_dict(self._handle_object_response(status, body))

    def close(self) -> None:
        self.transport.close()

    def _handle_response_data(self, status: int, body: dict[str, Any]) -> Any:
        if status in {401, 403}:
            raise RagflowAuthError("RAGFlow authentication failed")
        if status == 404:
            raise RagflowRequestError("RAGFlow resource not found")
        if 400 <= status < 500:
            raise RagflowRequestError(_response_message(body, f"RAGFlow request failed: {status}"))
        if 500 <= status < 600:
            raise RagflowServerError(_response_message(body, f"RAGFlow server error: {status}"))
        if not 200 <= status < 300:
            raise RagflowResponseError(f"Unexpected RAGFlow status code: {status}")

        code = body.get("code")
        if code not in (None, 0):
            raise RagflowRequestError(_response_message(body, f"RAGFlow error code: {code}"))

        return body.get("data", {})

    def _handle_object_response(self, status: int, body: dict[str, Any]) -> dict[str, Any]:
        data = self._handle_response_data(status, body)
        if data is None:
            return {}
        if not isinstance(data, dict):
            raise RagflowResponseError("RAGFlow data field must be an object")
        return data

    def _handle_document_upload_response(
        self,
        status: int,
        body: dict[str, Any],
    ) -> dict[str, Any]:
        data = self._handle_response_data(status, body)
        if isinstance(data, dict):
            docs = data.get("docs")
            if isinstance(docs, list) and docs and isinstance(docs[0], dict):
                return docs[0]
            return data
        if isinstance(data, list) and data and isinstance(data[0], dict):
            return data[0]
        raise RagflowResponseError("RAGFlow upload data field must be a document object")


def _response_message(body: dict[str, Any], default: str) -> str:
    message = body.get("message")
    return message if isinstance(message, str) and message else default


def _dataset_from_dict(data: dict[str, Any]) -> DatasetResponse:
    return DatasetResponse(
        id=str(data.get("id", "")),
        name=str(data.get("name", "")),
        chunk_method=str(data.get("chunk_method", "")),
        embedding_model=str(data.get("embedding_model", "")),
        created_at=str(data.get("created_at", "")),
    )


def _document_from_dict(data: dict[str, Any]) -> DocumentResponse:
    return DocumentResponse(
        id=str(data.get("id", "")),
        name=str(data.get("name", "")),
        size=int(data.get("size", 0)),
        status=str(data.get("run", data.get("status", ""))),
        chunk_count=int(data.get("chunk_count", 0)),
        progress=float(data.get("progress", 0.0)),
        created_at=str(data.get("created_at", data.get("create_date", ""))),
    )


def _document_from_docs_response(data: dict[str, Any]) -> DocumentResponse:
    docs = data.get("docs", ())
    if not isinstance(docs, list) or not docs or not isinstance(docs[0], dict):
        raise RagflowResponseError("RAGFlow documents response must contain docs")
    return _document_from_dict(docs[0])


def _retrieval_response_from_dict(data: dict[str, Any]) -> RetrievalResponse:
    raw_hits = data.get("chunks", data.get("hits", ()))
    if raw_hits is None:
        raw_hits = ()
    if not isinstance(raw_hits, list):
        raise RagflowResponseError("RAGFlow retrieval response must contain a hits list")
    hits = tuple(
        _retrieval_hit_from_dict(item, index + 1)
        for index, item in enumerate(raw_hits)
        if isinstance(item, dict)
    )
    if len(hits) != len(raw_hits):
        raise RagflowResponseError("RAGFlow retrieval hits must be objects")
    return RetrievalResponse(hits=hits, total=int(data.get("total", len(hits))))


def _retrieval_hit_from_dict(data: dict[str, Any], fallback_rank: int) -> RetrievalHit:
    content = data.get("content", data.get("text", data.get("chunk_content", "")))
    score = data.get("score", data.get("similarity", data.get("similarity_score")))
    return RetrievalHit(
        content=str(content or ""),
        document_id=optional_str(data.get("document_id", data.get("doc_id"))),
        document_name=optional_str(data.get("document_name", data.get("doc_name"))),
        dataset_id=optional_str(data.get("dataset_id")),
        chunk_id=optional_str(data.get("chunk_id", data.get("id"))),
        section_title=optional_str(data.get("section_title", data.get("title"))),
        score=float(score) if score is not None else None,
        rank=int(data.get("rank", fallback_rank) or fallback_rank),
        source=dict(data),
    )


def optional_str(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value)
    return text if text else None
