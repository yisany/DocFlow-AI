from pathlib import Path

import pytest
from docflow_storage import LocalFileStorage, StorageKeyError


def test_local_storage_writes_and_reads_bytes(tmp_path: Path) -> None:
    storage = LocalFileStorage(tmp_path)

    key = storage.write_bytes("documents/input.docx", b"content")

    assert key == "documents/input.docx"
    assert storage.exists(key)
    assert storage.read_bytes(key) == b"content"
    assert storage.resolve_path(key).is_relative_to(tmp_path.resolve())


def test_local_storage_copies_file_to_storage_root(tmp_path: Path) -> None:
    source = tmp_path / "source.docx"
    source.write_bytes(b"docx")
    storage = LocalFileStorage(tmp_path / "storage")

    storage.write_file(source, "uploads/source.docx")

    assert (tmp_path / "storage" / "uploads" / "source.docx").read_bytes() == b"docx"


@pytest.mark.parametrize(
    "storage_key",
    [
        "",
        " ../outside.docx",
        "../outside.docx",
        "documents/../outside.docx",
        "/absolute/outside.docx",
        "documents\\outside.docx",
    ],
)
def test_local_storage_rejects_unsafe_keys(tmp_path: Path, storage_key: str) -> None:
    storage = LocalFileStorage(tmp_path)

    with pytest.raises(StorageKeyError):
        storage.resolve_path(storage_key)
