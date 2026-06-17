from dataclasses import dataclass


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
