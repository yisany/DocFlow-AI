from dataclasses import dataclass
from pathlib import PurePath


class UploadValidationError(ValueError):
    pass


@dataclass(frozen=True)
class ValidatedUpload:
    filename: str
    size_bytes: int


def validate_docx_upload(
    filename: str | None,
    size_bytes: int,
    max_upload_bytes: int,
) -> ValidatedUpload:
    return validate_document_upload(filename, size_bytes, max_upload_bytes)


def validate_document_upload(
    filename: str | None,
    size_bytes: int,
    max_upload_bytes: int,
) -> ValidatedUpload:
    safe_filename = validate_upload_filename(filename)
    validate_upload_size(size_bytes, max_upload_bytes)
    return ValidatedUpload(filename=safe_filename, size_bytes=size_bytes)


def validate_upload_filename(filename: str | None) -> str:
    if filename is None:
        raise UploadValidationError("filename is required")

    safe_filename = filename.strip()
    if not safe_filename:
        raise UploadValidationError("filename is required")
    if safe_filename != filename:
        raise UploadValidationError("filename must not contain surrounding whitespace")
    if "/" in safe_filename or "\\" in safe_filename:
        raise UploadValidationError("filename must not contain path separators")
    if PurePath(safe_filename).name != safe_filename:
        raise UploadValidationError("filename must not contain path components")
    if safe_filename in {".", ".."}:
        raise UploadValidationError("filename is not allowed")
    if PurePath(safe_filename).suffix.lower() not in {".docx", ".md", ".markdown", ".txt"}:
        raise UploadValidationError("only .docx, .md, .markdown, and .txt files are supported")

    return safe_filename


def validate_upload_size(size_bytes: int, max_upload_bytes: int) -> None:
    if size_bytes <= 0:
        raise UploadValidationError("file must not be empty")
    if max_upload_bytes <= 0:
        raise UploadValidationError("max upload size must be positive")
    if size_bytes > max_upload_bytes:
        raise UploadValidationError("file exceeds maximum upload size")
