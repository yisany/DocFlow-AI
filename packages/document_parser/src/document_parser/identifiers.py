import re
from enum import StrEnum

_SNAKE_CASE = re.compile(r"^[a-z][a-z0-9]*(?:_[a-z0-9]+)*$")
_KEBAB_CASE = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")


class ExtractionCapability(StrEnum):
    HEADINGS = "headings"
    PARAGRAPHS = "paragraphs"
    LISTS = "lists"
    TABLES_BASIC = "tables_basic"
    TABLES_STRUCTURED = "tables_structured"
    MEDIA_REF = "media_ref"
    MEDIA_EXTRACT = "media_extract"
    SOURCE_LOCATION = "source_location"
    SOURCE_SPAN = "source_span"
    METADATA = "metadata"


def validate_document_type(value: str) -> str:
    return _validate_identifier(value, _SNAKE_CASE, "document_type")


def validate_profile(value: str) -> str:
    return _validate_identifier(value, _KEBAB_CASE, "profile")


def validate_parser_id(value: str) -> str:
    return _validate_identifier(value, _KEBAB_CASE, "parser_id")


def _validate_identifier(value: str, pattern: re.Pattern[str], field_name: str) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError(f"invalid {field_name}: {value!r}")
    return value
