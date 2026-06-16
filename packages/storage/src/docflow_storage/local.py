from pathlib import Path
from shutil import copyfileobj

from docflow_storage.models import StorageKeyError


class LocalFileStorage:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def resolve_path(self, storage_key: str) -> Path:
        key = validate_storage_key(storage_key)
        path = (self.root / key).resolve()
        if self.root != path and self.root not in path.parents:
            raise StorageKeyError("storage key resolves outside storage root")
        return path

    def write_bytes(self, storage_key: str, content: bytes) -> str:
        path = self.resolve_path(storage_key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return storage_key

    def write_file(self, source: Path, storage_key: str) -> str:
        path = self.resolve_path(storage_key)
        path.parent.mkdir(parents=True, exist_ok=True)
        with source.open("rb") as input_file, path.open("wb") as output_file:
            copyfileobj(input_file, output_file)
        return storage_key

    def read_bytes(self, storage_key: str) -> bytes:
        return self.resolve_path(storage_key).read_bytes()

    def exists(self, storage_key: str) -> bool:
        return self.resolve_path(storage_key).exists()


def validate_storage_key(storage_key: str) -> str:
    if not storage_key or storage_key.strip() != storage_key:
        raise StorageKeyError("storage key must be non-empty and trimmed")
    if "\\" in storage_key:
        raise StorageKeyError("storage key must use forward slashes")

    path = Path(storage_key)
    if path.is_absolute():
        raise StorageKeyError("storage key must be relative")
    if any(part in {"", ".", ".."} for part in path.parts):
        raise StorageKeyError("storage key contains unsafe path segments")

    return storage_key
