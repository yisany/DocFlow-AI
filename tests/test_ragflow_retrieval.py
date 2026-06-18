import pytest
from ragflow_client import (
    HttpxRagflowClient,
    RagflowResponseError,
    RagflowServerError,
    RagflowSettings,
    RetrievalRequest,
)
from test_ragflow_client_mock import MockTransport


@pytest.fixture
def settings() -> RagflowSettings:
    return RagflowSettings(
        base_url="http://mock-ragflow:9380",
        api_key="mock-key",
        timeout=10.0,
        upload_timeout=30.0,
    )


def test_retrieval_accepts_empty_results(settings: RagflowSettings) -> None:
    client = HttpxRagflowClient(
        settings,
        transport=MockTransport([(200, {"code": 0, "data": {"chunks": [], "total": 0}})]),
    )

    result = client.retrieve(RetrievalRequest(question="missing", dataset_ids=("ds-1",)))

    assert result.hits == ()
    assert result.total == 0


def test_retrieval_converts_remote_errors(settings: RagflowSettings) -> None:
    client = HttpxRagflowClient(
        settings,
        transport=MockTransport([(500, {"message": "remote failed"})]),
    )

    with pytest.raises(RagflowServerError) as exc_info:
        client.retrieve(RetrievalRequest(question="q", dataset_ids=("ds-1",)))

    assert "mock-key" not in str(exc_info.value)


def test_retrieval_rejects_non_object_hits(settings: RagflowSettings) -> None:
    client = HttpxRagflowClient(
        settings,
        transport=MockTransport([(200, {"code": 0, "data": {"chunks": ["bad"]}})]),
    )

    with pytest.raises(RagflowResponseError, match="hits must be objects"):
        client.retrieve(RetrievalRequest(question="q", dataset_ids=("ds-1",)))


def test_retrieval_maps_missing_optional_fields(settings: RagflowSettings) -> None:
    client = HttpxRagflowClient(
        settings,
        transport=MockTransport(
            [
                (
                    200,
                    {
                        "code": 0,
                        "data": {
                            "hits": [
                                {
                                    "text": "content",
                                    "id": "chunk-1",
                                }
                            ]
                        },
                    },
                )
            ]
        ),
    )

    result = client.retrieve(RetrievalRequest(question="q", dataset_ids=("ds-1",)))

    assert result.total == 1
    assert result.hits[0].content == "content"
    assert result.hits[0].chunk_id == "chunk-1"
    assert result.hits[0].document_id is None
