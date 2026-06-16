from enum import StrEnum


class JobStatus(StrEnum):
    UPLOADED = "uploaded"
    PARSING = "parsing"
    PARSED = "parsed"
    INDEXING = "indexing"
    READY = "ready"
    FAILED = "failed"


class DocumentStatus(StrEnum):
    UPLOADED = "uploaded"
    PARSING = "parsing"
    PARSED = "parsed"
    FAILED = "failed"


class ArtifactKind(StrEnum):
    MARKDOWN = "markdown"
    JSON = "json"
    IMAGE = "image"
    ZIP = "zip"
    OTHER = "other"
