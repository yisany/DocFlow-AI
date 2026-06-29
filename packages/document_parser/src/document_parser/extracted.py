from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from document_parser.routing import _validate_json_mapping


class BlockType(StrEnum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    TABLE = "table"
    IMAGE = "image"
    LIST = "list"
    NOTE = "note"


class SourceLocationKind(StrEnum):
    PAGE = "page"
    PARAGRAPH = "paragraph"
    TABLE = "table"
    WORKSHEET_RANGE = "worksheet_range"
    SLIDE = "slide"
    NODE = "node"


@dataclass(frozen=True, slots=True)
class SourceLocation:
    kind: SourceLocationKind
    index: int | None = None
    reference: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.kind, SourceLocationKind):
            raise ValueError("kind must be a SourceLocationKind")
        if self.index is not None and self.index < 0:
            raise ValueError("source location index must not be negative")
        if self.index is None and not self.reference:
            raise ValueError("source location requires an index or reference")
        _validate_json_mapping(self.metadata, "metadata")


@dataclass(frozen=True, slots=True)
class SourceSpan:
    start: int
    end: int

    def __post_init__(self) -> None:
        if self.start < 0 or self.end < self.start:
            raise ValueError("source span must satisfy 0 <= start <= end")


@dataclass(frozen=True, slots=True)
class ExtractedBlock:
    block_id: str
    type: BlockType
    order_index: int
    text: str = ""
    level: int | None = None
    source_location: SourceLocation | None = None
    source_span: SourceSpan | None = None
    resource_ref: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.block_id:
            raise ValueError("block_id must not be empty")
        if not isinstance(self.type, BlockType):
            raise ValueError("type must be a BlockType")
        if self.order_index < 0:
            raise ValueError("order_index must not be negative")
        if self.level is not None and self.level <= 0:
            raise ValueError("level must be positive")
        _validate_json_mapping(self.metadata, "metadata")


@dataclass(frozen=True, slots=True)
class ExtractedTable:
    resource_id: str
    rows: tuple[tuple[str, ...], ...]
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.resource_id:
            raise ValueError("table resource_id must not be empty")
        _validate_json_mapping(self.metadata, "metadata")


@dataclass(frozen=True, slots=True)
class ExtractedMedia:
    resource_id: str
    media_type: str
    source_name: str | None = None
    content: bytes | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.resource_id or not self.media_type:
            raise ValueError("media resource_id and media_type must not be empty")
        _validate_json_mapping(self.metadata, "metadata")


@dataclass(frozen=True, slots=True)
class ExtractedDocument:
    blocks: tuple[ExtractedBlock, ...]
    tables: tuple[ExtractedTable, ...] = ()
    media: tuple[ExtractedMedia, ...] = ()
    source_metadata: dict[str, Any] = field(default_factory=dict)
    warnings: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        block_ids = [block.block_id for block in self.blocks]
        if len(block_ids) != len(set(block_ids)):
            raise ValueError("block_id values must be unique")
        order_indexes = [block.order_index for block in self.blocks]
        if len(order_indexes) != len(set(order_indexes)) or order_indexes != sorted(order_indexes):
            raise ValueError("order_index values must be unique and strictly increasing")

        table_ids = [table.resource_id for table in self.tables]
        media_ids = [item.resource_id for item in self.media]
        resource_ids = table_ids + media_ids
        if len(resource_ids) != len(set(resource_ids)):
            raise ValueError("resource_id values must be unique")
        known_resources = set(resource_ids)
        known_tables = set(table_ids)
        known_media = set(media_ids)
        for block in self.blocks:
            if block.resource_ref is not None and block.resource_ref not in known_resources:
                raise ValueError(f"dangling resource_ref: {block.resource_ref}")
            if block.type in {BlockType.TABLE, BlockType.IMAGE} and block.resource_ref is None:
                raise ValueError(f"{block.type.value} block requires resource_ref")
            if block.type is BlockType.TABLE and block.resource_ref not in known_tables:
                raise ValueError("table block must reference a table resource")
            if block.type is BlockType.IMAGE and block.resource_ref not in known_media:
                raise ValueError("image block must reference a media resource")
        _validate_json_mapping(self.source_metadata, "source_metadata")
