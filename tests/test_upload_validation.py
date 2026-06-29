import pytest
from docflow_api.config import Settings
from docflow_api.upload_validation import UploadValidationError, validate_docx_upload


def test_validate_docx_upload_accepts_safe_docx_filename() -> None:
    result = validate_docx_upload("Manual.DOCX", size_bytes=1024, max_upload_bytes=2048)

    assert result.filename == "Manual.DOCX"
    assert result.size_bytes == 1024


@pytest.mark.parametrize("filename", ["notes.md", "notes.markdown", "notes.txt"])
def test_validate_document_upload_accepts_v04_lightweight_formats(filename: str) -> None:
    result = validate_docx_upload(filename, size_bytes=10, max_upload_bytes=20)

    assert result.filename == filename


def test_default_max_upload_size_is_positive() -> None:
    assert Settings().max_upload_bytes > 0


@pytest.mark.parametrize(
    "filename",
    [
        None,
        "",
        " manual.docx",
        "manual.pdf",
        "manual.doc",
        "../manual.docx",
        "folder/manual.docx",
        "folder\\manual.docx",
        ".",
        "..",
    ],
)
def test_validate_docx_upload_rejects_unsafe_filenames(filename: str | None) -> None:
    with pytest.raises(UploadValidationError):
        validate_docx_upload(filename, size_bytes=1024, max_upload_bytes=2048)


@pytest.mark.parametrize("size_bytes", [0, -1, 2049])
def test_validate_docx_upload_rejects_invalid_sizes(size_bytes: int) -> None:
    with pytest.raises(UploadValidationError):
        validate_docx_upload("manual.docx", size_bytes=size_bytes, max_upload_bytes=2048)
