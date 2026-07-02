from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class ParseOptions:
    render_pages: bool = True
    use_llm: bool = False
    parser_id: str | None = None
    title: str | None = None
    create_zip: bool = True
    keep_temp: bool = False
    keep_intermediate: bool = False
    dpi: int = 160


@dataclass(frozen=True, slots=True)
class ParseResult:
    extractor_id: str
    source_path: Path
    output_dir: Path
    primary_markdown: Path
    artifacts: tuple[Path, ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)
