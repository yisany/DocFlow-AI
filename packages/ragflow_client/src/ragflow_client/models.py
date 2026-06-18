from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class DatasetResponse:
    id: str
    name: str
    chunk_method: str
    embedding_model: str
    created_at: str


@dataclass(frozen=True, slots=True)
class DatasetListResponse:
    datasets: tuple[DatasetResponse, ...]
    total: int


@dataclass(frozen=True, slots=True)
class DocumentResponse:
    id: str
    name: str
    size: int
    status: str
    chunk_count: int
    progress: float
    created_at: str


@dataclass(frozen=True, slots=True)
class DocumentListResponse:
    documents: tuple[DocumentResponse, ...]
    total: int


@dataclass(frozen=True, slots=True)
class RetrievalRequest:
    question: str
    dataset_ids: tuple[str, ...]
    document_ids: tuple[str, ...] = ()
    top_k: int = 5
    similarity_threshold: float | None = None
    vector_similarity_weight: float | None = None


@dataclass(frozen=True, slots=True)
class RetrievalHit:
    content: str
    document_id: str | None
    document_name: str | None
    dataset_id: str | None
    chunk_id: str | None
    section_title: str | None
    score: float | None
    rank: int
    source: dict[str, Any]


@dataclass(frozen=True, slots=True)
class RetrievalResponse:
    hits: tuple[RetrievalHit, ...]
    total: int
