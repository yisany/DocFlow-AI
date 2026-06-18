from pathlib import Path
from typing import Any, Protocol

from ragflow_client.models import RetrievalRequest, RetrievalResponse


class HttpTransport(Protocol):
    def request(
        self,
        method: str,
        url: str,
        headers: dict[str, str] | None = None,
        json: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        timeout: float | None = None,
    ) -> tuple[int, dict[str, Any]]:
        ...

    def close(self) -> None:
        ...


class RagflowClient(Protocol):
    def create_dataset(self, name: str, **kwargs: Any) -> Any:
        ...

    def list_datasets(self, page: int = 1, page_size: int = 30) -> Any:
        ...

    def get_dataset(self, dataset_id: str) -> Any:
        ...

    def delete_dataset(self, dataset_id: str) -> None:
        ...

    def upload_document(self, dataset_id: str, file_path: Path, **kwargs: Any) -> Any:
        ...

    def get_document(self, dataset_id: str, document_id: str) -> Any:
        ...

    def list_documents(self, dataset_id: str, page: int = 1, page_size: int = 30) -> Any:
        ...

    def delete_document(self, document_id: str) -> None:
        ...

    def start_parsing(self, dataset_id: str, document_ids: list[str]) -> None:
        ...

    def stop_parsing(self, dataset_id: str, document_ids: list[str]) -> None:
        ...

    def retrieve(self, request: RetrievalRequest) -> RetrievalResponse:
        ...

    def close(self) -> None:
        ...
