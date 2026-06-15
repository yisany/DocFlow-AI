from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from zipfile import BadZipFile, ZipFile

SUPPORTED_INPUTS = {".docx"}


@dataclass
class NormalizedDocument:
    source_file: Path
    docx_path: Path | None
    pdf_path: Path | None


def find_soffice() -> str:
    candidates = [
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return candidate
    for command in ("soffice.exe", "soffice", "libreoffice"):
        path = shutil.which(command)
        if path and not path.lower().endswith(".com"):
            return path
    for command in ("soffice", "libreoffice"):
        path = shutil.which(command)
        if path:
            return path
    raise RuntimeError(
        "找不到 LibreOffice。请安装 LibreOffice，并把 soffice.exe 所在目录加入 PATH。"
    )


def run_command(args: list[str]) -> None:
    completed = subprocess.run(
        args,
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            "命令执行失败：\n"
            + " ".join(args)
            + "\n\nSTDOUT:\n"
            + completed.stdout
            + "\nSTDERR:\n"
            + completed.stderr
        )


def convert_with_libreoffice(input_file: Path, out_dir: Path, target_ext: str) -> Path:
    soffice = find_soffice()
    out_dir.mkdir(parents=True, exist_ok=True)
    target_format = {".docx": "docx", ".pdf": "pdf"}[target_ext]
    run_command(
        [
            soffice,
            "--headless",
            "--convert-to",
            target_format,
            "--outdir",
            str(out_dir),
            str(input_file),
        ]
    )
    expected = out_dir / f"{input_file.stem}{target_ext}"
    if expected.exists():
        return expected
    candidates = list(out_dir.glob(f"*{target_ext}"))
    if not candidates:
        raise FileNotFoundError(f"LibreOffice 未生成 {target_ext} 文件")
    return candidates[0]


def validate_docx_container(docx_file: Path) -> None:
    try:
        with ZipFile(docx_file) as docx:
            names = set(docx.namelist())
    except BadZipFile as exc:
        raise ValueError(
            f"输入文件不是有效的 .docx 容器：{docx_file}\n"
            "请用 Word/WPS/LibreOffice 打开原文件，并重新另存为标准 .docx 后再转换。"
        ) from exc

    required_parts = {"[Content_Types].xml", "word/document.xml"}
    missing_parts = sorted(required_parts - names)
    if missing_parts:
        raise ValueError(
            f"输入文件不是有效的 .docx：{docx_file}\n"
            + "缺少必要内容："
            + ", ".join(missing_parts)
            + "\n请用 Word/WPS/LibreOffice 打开原文件，并重新另存为标准 .docx 后再转换。"
        )


def normalize_input(
    input_file: Path,
    intermediate_dir: Path,
    create_pdf: bool = True,
) -> NormalizedDocument:
    input_file = input_file.resolve()
    suffix = input_file.suffix.lower()
    if suffix not in SUPPORTED_INPUTS:
        raise ValueError("仅支持 .docx 文件；请先用 Word/WPS/LibreOffice 将 .docs 另存为 .docx")
    validate_docx_container(input_file)

    intermediate_dir.mkdir(parents=True, exist_ok=True)
    docx_path: Path | None = None
    pdf_path: Path | None = None
    ascii_source = intermediate_dir / f"source{suffix}"
    shutil.copyfile(input_file, ascii_source)

    docx_path = intermediate_dir / "normalized.docx"
    shutil.copyfile(ascii_source, docx_path)
    if create_pdf:
        try:
            converted_pdf = convert_with_libreoffice(ascii_source, intermediate_dir, ".pdf")
            pdf_path = intermediate_dir / "normalized.pdf"
            shutil.copyfile(converted_pdf, pdf_path)
        except RuntimeError as exc:
            (intermediate_dir / "normalization-warning.txt").write_text(
                "DOCX 转 PDF 失败，已跳过页面预览：\n" + str(exc),
                encoding="utf-8",
            )

    return NormalizedDocument(source_file=input_file, docx_path=docx_path, pdf_path=pdf_path)
