from pathlib import Path
from typing import Any

import pytest
from ragflow_client import (
    HttpxRagflowClient,
    RagflowAuthError,
    RagflowConfigError,
    RagflowNetworkError,
    RagflowRequestError,
    RagflowResponseError,
    RagflowServerError,
    RagflowSettings,
    RagflowTimeoutError,
    RetrievalRequest,
)


class MockTransport:
    def __init__(self, responses: list[tuple[int, dict[str, Any]]] | None = None) -> None:
        self.responses = responses or []
        self.calls: list[dict[str, Any]] = []

    def request(
        self,
        method: str,
        url: str,
        headers: dict[str, str] | None = None,
        json: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        timeout: float | None = None,
    ) -> tuple[int, dict[str, Any]]:
        self.calls.append(
            {
                "method": method,
                "url": url,
                "headers": headers,
                "json": json,
                "files": files,
                "timeout": timeout,
            }
        )
        if not self.responses:
            raise RuntimeError("No mock response available")
        return self.responses.pop(0)

    def close(self) -> None:
        pass


class ErrorTransport(MockTransport):
    def __init__(self, error: Exception) -> None:
        super().__init__()
        self.error = error

    def request(
        self,
        method: str,
        url: str,
        headers: dict[str, str] | None = None,
        json: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        timeout: float | None = None,
    ) -> tuple[int, dict[str, Any]]:
        raise self.error


@pytest.fixture
def settings() -> RagflowSettings:
    return RagflowSettings(
        base_url="http://mock-ragflow:9380",
        api_key="mock-key",
        timeout=10.0,
        upload_timeout=30.0,
    )


def test_client_init_requires_complete_settings():
    with pytest.raises(RagflowConfigError, match="not configured"):
        HttpxRagflowClient(RagflowSettings(_env_file=None))


def test_client_init_accepts_injected_transport(settings):
    transport = MockTransport()
    client = HttpxRagflowClient(settings, transport=transport)

    assert client.settings == settings
    assert client.transport == transport


def test_create_dataset_success(settings):
    transport = MockTransport(
        [
            (
                200,
                {
                    "code": 0,
                    "data": {
                        "id": "ds-1",
                        "name": "kb",
                        "chunk_method": "naive",
                        "embedding_model": "model-a",
                        "created_at": "2026-06-17T10:00:00Z",
                    },
                },
            )
        ]
    )
    client = HttpxRagflowClient(settings, transport=transport)

    result = client.create_dataset("kb", description="demo")

    assert result.id == "ds-1"
    assert result.name == "kb"
    assert result.chunk_method == "naive"
    assert transport.calls[0]["method"] == "POST"
    assert transport.calls[0]["url"] == "/api/v1/datasets"
    assert transport.calls[0]["json"]["description"] == "demo"


def test_list_datasets_success(settings):
    transport = MockTransport(
        [
            (
                200,
                {
                    "code": 0,
                    "data": {
                        "datasets": [
                            {
                                "id": "ds-1",
                                "name": "kb-1",
                                "chunk_method": "naive",
                                "embedding_model": "model-a",
                                "created_at": "2026-06-17",
                            },
                            {
                                "id": "ds-2",
                                "name": "kb-2",
                                "chunk_method": "qa",
                                "embedding_model": "model-b",
                                "created_at": "2026-06-18",
                            },
                        ],
                        "total": 2,
                    },
                },
            )
        ]
    )
    client = HttpxRagflowClient(settings, transport=transport)

    result = client.list_datasets(page=2, page_size=10)

    assert result.total == 2
    assert [dataset.id for dataset in result.datasets] == ["ds-1", "ds-2"]
    assert transport.calls[0]["url"] == "/api/v1/datasets?page=2&page_size=10"


def test_get_and_delete_dataset(settings):
    transport = MockTransport(
        [
            (
                200,
                {
                    "code": 0,
                    "data": {
                        "id": "ds-1",
                        "name": "kb",
                        "chunk_method": "naive",
                        "embedding_model": "model-a",
                        "created_at": "2026-06-17",
                    },
                },
            ),
            (200, {"code": 0, "data": {}}),
        ]
    )
    client = HttpxRagflowClient(settings, transport=transport)

    assert client.get_dataset("ds-1").id == "ds-1"
    client.delete_dataset("ds-1")

    assert transport.calls[0]["url"] == "/api/v1/datasets/ds-1"
    assert transport.calls[1]["method"] == "DELETE"


def test_upload_document_uses_upload_timeout(settings, tmp_path):
    document_path = tmp_path / "doc.md"
    document_path.write_text("# Demo", encoding="utf-8")
    transport = MockTransport(
        [
            (
                200,
                {
                    "code": 0,
                    "data": {
                        "id": "doc-1",
                        "name": "doc.md",
                        "size": 6,
                        "status": "GREEN",
                        "chunk_count": 1,
                        "progress": 1.0,
                        "created_at": "2026-06-17",
                    },
                },
            )
        ]
    )
    client = HttpxRagflowClient(settings, transport=transport)

    result = client.upload_document("ds-1", document_path)

    assert result.id == "doc-1"
    assert result.status == "GREEN"
    assert transport.calls[0]["url"] == "/api/v1/datasets/ds-1/documents"
    assert transport.calls[0]["timeout"] == settings.upload_timeout
    assert "file" in transport.calls[0]["files"]


def test_upload_document_accepts_list_data_response(settings, tmp_path):
    document_path = tmp_path / "doc.md"
    document_path.write_text("# Demo", encoding="utf-8")
    transport = MockTransport(
        [
            (
                200,
                {
                    "code": 0,
                    "data": [
                        {
                            "id": "doc-1",
                            "name": "doc.md",
                            "size": 6,
                            "status": "GREEN",
                            "chunk_count": 1,
                            "progress": 1.0,
                            "created_at": "2026-06-18",
                        }
                    ],
                },
            )
        ]
    )
    client = HttpxRagflowClient(settings, transport=transport)

    result = client.upload_document("ds-1", document_path)

    assert result.id == "doc-1"
    assert result.name == "doc.md"


def test_upload_document_accepts_docs_data_response(settings, tmp_path):
    document_path = tmp_path / "doc.md"
    document_path.write_text("# Demo", encoding="utf-8")
    transport = MockTransport(
        [
            (
                200,
                {
                    "code": 0,
                    "data": {
                        "docs": [
                            {
                                "id": "doc-1",
                                "name": "doc.md",
                                "size": 6,
                                "run": "UNSTART",
                                "chunk_count": 0,
                                "progress": 0.0,
                                "create_date": "2026-06-18",
                            }
                        ],
                        "total_datasets": 1,
                    },
                },
            )
        ]
    )
    client = HttpxRagflowClient(settings, transport=transport)

    result = client.upload_document("ds-1", document_path)

    assert result.id == "doc-1"
    assert result.status == "UNSTART"


def test_document_query_methods(settings):
    transport = MockTransport(
        [
            (
                200,
                {
                    "code": 0,
                    "data": {
                        "docs": [
                            {
                                "id": "doc-1",
                                "name": "doc.md",
                                "size": 6,
                                "run": "RUNNING",
                                "chunk_count": 0,
                                "progress": 0.5,
                                "create_date": "2026-06-17",
                            }
                        ],
                        "total_datasets": 1,
                    },
                },
            ),
            (
                200,
                {
                    "code": 0,
                    "data": {
                        "docs": [
                            {
                                "id": "doc-1",
                                "name": "doc.md",
                                "size": 6,
                                "run": "DONE",
                                "chunk_count": 1,
                                "progress": 1.0,
                                "create_date": "2026-06-17",
                            }
                        ],
                        "total_datasets": 1,
                    },
                },
            ),
            (200, {"code": 0, "data": {}}),
        ]
    )
    client = HttpxRagflowClient(settings, transport=transport)

    assert client.get_document("ds-1", "doc-1").progress == 0.5
    assert client.list_documents("ds-1").total == 1
    client.delete_document("doc-1")

    assert transport.calls[0]["url"] == "/api/v1/datasets/ds-1/documents?id=doc-1"
    assert transport.calls[1]["url"] == "/api/v1/datasets/ds-1/documents?page=1&page_size=30"
    assert transport.calls[2]["method"] == "DELETE"


def test_parsing_control_methods(settings):
    transport = MockTransport([(200, {"code": 0, "data": {}}), (200, {"code": 0, "data": {}})])
    client = HttpxRagflowClient(settings, transport=transport)

    client.start_parsing("ds-1", ["doc-1"])
    client.stop_parsing("ds-1", ["doc-1"])

    assert transport.calls[0]["method"] == "POST"
    assert transport.calls[0]["url"] == "/api/v1/datasets/ds-1/chunks"
    assert transport.calls[0]["json"] == {"document_ids": ["doc-1"]}
    assert transport.calls[1]["method"] == "DELETE"
    assert transport.calls[1]["url"] == "/api/v1/datasets/ds-1/chunks"
    assert transport.calls[1]["json"] == {"document_ids": ["doc-1"]}


def test_retrieve_success(settings):
    transport = MockTransport(
        [
            (
                200,
                {
                    "code": 0,
                    "data": {
                        "chunks": [
                            {
                                "content": "Audit evidence requirements",
                                "document_id": "rag-doc-1",
                                "document_name": "manual.md",
                                "dataset_id": "ds-1",
                                "chunk_id": "chunk-1",
                                "section_title": "Audit",
                                "score": 0.91,
                                "rank": 1,
                            }
                        ],
                        "total": 1,
                    },
                },
            )
        ]
    )
    client = HttpxRagflowClient(settings, transport=transport)

    result = client.retrieve(
        RetrievalRequest(
            question="How to prepare audits?",
            dataset_ids=("ds-1",),
            document_ids=("doc-1",),
            top_k=3,
            similarity_threshold=0.2,
            vector_similarity_weight=0.7,
        )
    )

    assert result.total == 1
    assert result.hits[0].content == "Audit evidence requirements"
    assert result.hits[0].document_id == "rag-doc-1"
    assert result.hits[0].score == 0.91
    assert transport.calls[0]["method"] == "POST"
    assert transport.calls[0]["url"] == "/api/v1/retrieval"
    assert transport.calls[0]["json"] == {
        "question": "How to prepare audits?",
        "dataset_ids": ["ds-1"],
        "document_ids": ["doc-1"],
        "top_k": 3,
        "similarity_threshold": 0.2,
        "vector_similarity_weight": 0.7,
    }


@pytest.mark.parametrize(
    ("status", "body", "error_type"),
    [
        (401, {"message": "unauthorized"}, RagflowAuthError),
        (403, {"message": "forbidden"}, RagflowAuthError),
        (400, {"message": "bad request"}, RagflowRequestError),
        (404, {"message": "missing"}, RagflowRequestError),
        (500, {"message": "server failed"}, RagflowServerError),
        (503, {"message": "unavailable"}, RagflowServerError),
    ],
)
def test_http_error_status_conversion(settings, status, body, error_type):
    client = HttpxRagflowClient(settings, transport=MockTransport([(status, body)]))

    with pytest.raises(error_type):
        client.list_datasets()


def test_business_error_code_conversion(settings):
    client = HttpxRagflowClient(
        settings,
        transport=MockTransport([(200, {"code": 1001, "message": "invalid dataset"})]),
    )

    with pytest.raises(RagflowRequestError, match="invalid dataset"):
        client.list_datasets()


def test_invalid_data_field_conversion(settings):
    client = HttpxRagflowClient(settings, transport=MockTransport([(200, {"code": 0, "data": []})]))

    with pytest.raises(RagflowResponseError, match="data field"):
        client.list_datasets()


def test_retrieve_rejects_invalid_hits_field(settings):
    client = HttpxRagflowClient(
        settings,
        transport=MockTransport([(200, {"code": 0, "data": {"chunks": {}}})]),
    )

    with pytest.raises(RagflowResponseError, match="hits list"):
        client.retrieve(RetrievalRequest(question="q", dataset_ids=("ds-1",)))


def test_missing_data_field_defaults_to_empty_object(settings):
    client = HttpxRagflowClient(settings, transport=MockTransport([(200, {"code": 0})]))

    result = client.list_datasets()

    assert result.datasets == ()
    assert result.total == 0


def test_transport_timeout_and_network_errors_are_not_wrapped(settings):
    timeout_client = HttpxRagflowClient(
        settings,
        transport=ErrorTransport(RagflowTimeoutError("timeout")),
    )
    network_client = HttpxRagflowClient(
        settings,
        transport=ErrorTransport(RagflowNetworkError("network")),
    )

    with pytest.raises(RagflowTimeoutError, match="timeout"):
        timeout_client.list_datasets()
    with pytest.raises(RagflowNetworkError, match="network"):
        network_client.list_datasets()


def test_multiple_calls_consume_responses_in_order(settings):
    transport = MockTransport(
        [
            (200, {"code": 0, "data": {"datasets": [], "total": 0}}),
            (200, {"code": 0, "data": {"datasets": [], "total": 1}}),
        ]
    )
    client = HttpxRagflowClient(settings, transport=transport)

    assert client.list_datasets().total == 0
    assert client.list_datasets().total == 1


def test_exhausted_mock_responses_raise_runtime_error(settings):
    client = HttpxRagflowClient(settings, transport=MockTransport())

    with pytest.raises(RuntimeError, match="No mock response"):
        client.list_datasets()


def test_mock_upload_accepts_path_objects(settings, tmp_path):
    document_path: Path = tmp_path / "doc.txt"
    document_path.write_text("content", encoding="utf-8")
    transport = MockTransport(
        [
            (
                200,
                {
                    "code": 0,
                    "data": {
                        "id": "doc-1",
                        "name": "doc.txt",
                        "size": 7,
                        "status": "GREEN",
                        "chunk_count": 1,
                        "progress": 1,
                        "created_at": "",
                    },
                },
            )
        ]
    )

    client = HttpxRagflowClient(settings, transport=transport)

    assert client.upload_document("ds-1", document_path).name == "doc.txt"
