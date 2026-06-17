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
        return _dataset_from_dict(self._handle_response(status, body))

    def list_datasets(self, page: int = 1, page_size: int = 30) -> DatasetListResponse:
        status, body = self.transport.request(
            "GET",
            f"/api/v1/datasets?page={page}&page_size={page_size}",
        )
        data = self._handle_response(status, body)
        return DatasetListResponse(
            datasets=tuple(_dataset_from_dict(item) for item in data.get("datasets", ())),
            total=int(data.get("total", 0)),
        )

    def get_dataset(self, dataset_id: str) -> DatasetResponse:
        status, body = self.transport.request("GET", f"/api/v1/datasets/{dataset_id}")
        return _dataset_from_dict(self._handle_response(status, body))

    def delete_dataset(self, dataset_id: str) -> None:
        status, body = self.transport.request("DELETE", f"/api/v1/datasets/{dataset_id}")
        self._handle_response(status, body)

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

        return _document_from_dict(self._handle_response(status, body))

    def get_document(self, document_id: str) -> DocumentResponse:
        status, body = self.transport.request("GET", f"/api/v1/documents/{document_id}")
        return _document_from_dict(self._handle_response(status, body))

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
        data = self._handle_response(status, body)
        return DocumentListResponse(
            documents=tuple(_document_from_dict(item) for item in data.get("documents", ())),
            total=int(data.get("total", 0)),
        )

    def delete_document(self, document_id: str) -> None:
        status, body = self.transport.request("DELETE", f"/api/v1/documents/{document_id}")
        self._handle_response(status, body)

    def start_parsing(self, dataset_id: str) -> None:
        status, body = self.transport.request("POST", f"/api/v1/datasets/{dataset_id}/parse")
        self._handle_response(status, body)

    def stop_parsing(self, dataset_id: str) -> None:
        status, body = self.transport.request("DELETE", f"/api/v1/datasets/{dataset_id}/parse")
        self._handle_response(status, body)

    def close(self) -> None:
        self.transport.close()

    def _handle_response(self, status: int, body: dict[str, Any]) -> dict[str, Any]:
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

        data = body.get("data", {})
        if data is None:
            return {}
        if not isinstance(data, dict):
            raise RagflowResponseError("RAGFlow data field must be an object")
        return data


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
        status=str(data.get("status", "")),
        chunk_count=int(data.get("chunk_count", 0)),
        progress=float(data.get("progress", 0.0)),
        created_at=str(data.get("created_at", "")),
    )
