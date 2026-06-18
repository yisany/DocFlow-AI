import pytest
from docflow_api.services.retrieval import RetrievalServiceError, retrieve_contexts
from ragflow_client import (
    RagflowRequestError,
    RetrievalHit,
    RetrievalRequest,
    RetrievalResponse,
)


class FakeRetrievalClient:
    def __init__(
        self,
        response: RetrievalResponse | None = None,
        error: Exception | None = None,
    ) -> None:
        self.response = response or RetrievalResponse(hits=(), total=0)
        self.error = error
        self.requests: list[RetrievalRequest] = []

    def retrieve(self, request: RetrievalRequest) -> RetrievalResponse:
        self.requests.append(request)
        if self.error is not None:
            raise self.error
        return self.response


def test_retrieve_contexts_normalizes_hits() -> None:
    client = FakeRetrievalClient(
        RetrievalResponse(
            hits=(
                RetrievalHit(
                    content="Second chunk",
                    document_id="rag-doc-2",
                    document_name="manual-b.md",
                    dataset_id="ds-1",
                    chunk_id="chunk-2",
                    section_title="B",
                    score=0.8,
                    rank=2,
                    source={"unused": "large"},
                ),
                RetrievalHit(
                    content="First chunk",
                    document_id="rag-doc-1",
                    document_name="manual-a.md",
                    dataset_id="ds-1",
                    chunk_id="chunk-1",
                    section_title="A",
                    score=0.9,
                    rank=1,
                    source={"unused": "large"},
                ),
            ),
            total=2,
        )
    )

    result = retrieve_contexts(
        client,
        dataset_id=" ds-1 ",
        question=" How to prepare audits? ",
        document_ids=["doc-1"],
        top_k=2,
    )

    assert result.total == 2
    assert [context.text for context in result.contexts] == ["First chunk", "Second chunk"]
    assert result.contexts[0].citation.document_title == "manual-a.md"
    assert result.contexts[0].citation.section_title == "A"
    assert result.contexts[0].citation.chunk_id == "chunk-1"
    assert result.contexts[0].citation.source_snapshot == {
        "external_document_id": "rag-doc-1",
        "external_dataset_id": "ds-1",
        "chunk_id": "chunk-1",
        "score": 0.9,
        "rank": 1,
    }
    assert client.requests[0] == RetrievalRequest(
        question="How to prepare audits?",
        dataset_ids=("ds-1",),
        document_ids=("doc-1",),
        top_k=2,
    )


def test_retrieve_contexts_returns_empty_result() -> None:
    client = FakeRetrievalClient(RetrievalResponse(hits=(), total=0))

    result = retrieve_contexts(client, dataset_id="ds-1", question="unknown")

    assert result.contexts == []
    assert result.total == 0


def test_retrieve_contexts_skips_blank_hits() -> None:
    client = FakeRetrievalClient(
        RetrievalResponse(
            hits=(
                RetrievalHit(
                    content=" ",
                    document_id=None,
                    document_name=None,
                    dataset_id=None,
                    chunk_id=None,
                    section_title=None,
                    score=None,
                    rank=1,
                    source={},
                ),
            ),
            total=1,
        )
    )

    result = retrieve_contexts(client, dataset_id="ds-1", question="question")

    assert result.contexts == []
    assert result.total == 1


def test_retrieve_contexts_rejects_invalid_request() -> None:
    client = FakeRetrievalClient()

    with pytest.raises(RetrievalServiceError, match="dataset id is required"):
        retrieve_contexts(client, dataset_id=" ", question="question")
    with pytest.raises(RetrievalServiceError, match="question is required"):
        retrieve_contexts(client, dataset_id="ds-1", question=" ")
    with pytest.raises(RetrievalServiceError, match="top_k"):
        retrieve_contexts(client, dataset_id="ds-1", question="question", top_k=0)


def test_retrieve_contexts_converts_client_errors() -> None:
    client = FakeRetrievalClient(error=RagflowRequestError("bad request"))

    with pytest.raises(RetrievalServiceError, match="retrieval failed: bad request"):
        retrieve_contexts(client, dataset_id="ds-1", question="question")
