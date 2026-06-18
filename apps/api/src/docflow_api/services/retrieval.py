from dataclasses import dataclass
from typing import Any

from ragflow_client import RagflowClientError, RetrievalHit, RetrievalRequest
from ragflow_client.protocol import RagflowClient

from docflow_api.services.conversations import CitationInput

DEFAULT_RETRIEVAL_TOP_K = 5
MAX_CONTEXT_EXCERPT_LENGTH = 1200


class RetrievalServiceError(RuntimeError):
    pass


@dataclass(frozen=True)
class RetrievalContext:
    text: str
    citation: CitationInput
    score: float | None
    rank: int


@dataclass(frozen=True)
class RetrievalResult:
    contexts: list[RetrievalContext]
    total: int


def retrieve_contexts(
    client: RagflowClient,
    *,
    dataset_id: str,
    question: str,
    document_ids: list[str] | None = None,
    top_k: int = DEFAULT_RETRIEVAL_TOP_K,
) -> RetrievalResult:
    normalized_dataset_id = dataset_id.strip()
    normalized_question = question.strip()
    if not normalized_dataset_id:
        raise RetrievalServiceError("dataset id is required")
    if not normalized_question:
        raise RetrievalServiceError("question is required")
    if top_k < 1:
        raise RetrievalServiceError("top_k must be greater than 0")

    try:
        response = client.retrieve(
            RetrievalRequest(
                question=normalized_question,
                dataset_ids=(normalized_dataset_id,),
                document_ids=tuple(document_ids or ()),
                top_k=top_k,
            )
        )
    except RagflowClientError as exc:
        raise RetrievalServiceError(f"retrieval failed: {exc}") from exc

    contexts = [normalize_hit(hit) for hit in response.hits if hit.content.strip()]
    contexts.sort(key=lambda context: (context.rank, -(context.score or 0.0)))
    return RetrievalResult(contexts=contexts, total=response.total)


def normalize_hit(hit: RetrievalHit) -> RetrievalContext:
    excerpt = truncate_text(hit.content.strip(), MAX_CONTEXT_EXCERPT_LENGTH)
    source_snapshot = compact_source_snapshot(hit)
    citation = CitationInput(
        document_title=hit.document_name,
        section_title=hit.section_title,
        chunk_id=hit.chunk_id,
        excerpt=excerpt,
        rank=hit.rank,
        source_snapshot=source_snapshot,
    )
    return RetrievalContext(
        text=excerpt,
        citation=citation,
        score=hit.score,
        rank=hit.rank,
    )


def compact_source_snapshot(hit: RetrievalHit) -> dict[str, Any]:
    snapshot: dict[str, Any] = {
        "external_document_id": hit.document_id,
        "external_dataset_id": hit.dataset_id,
        "chunk_id": hit.chunk_id,
        "score": hit.score,
        "rank": hit.rank,
    }
    return {key: value for key, value in snapshot.items() if value is not None}


def truncate_text(text: str, max_length: int) -> str:
    if len(text) <= max_length:
        return text
    return text[:max_length].rstrip()
