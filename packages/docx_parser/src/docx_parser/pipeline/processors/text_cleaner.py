from __future__ import annotations

import re


def clean_markdown(raw_markdown: str, profile: str = "job-guide") -> str:
    text = raw_markdown.replace("\r\n", "\n").replace("\r", "\n")
    text = remove_page_numbers(text)
    text = normalize_units(text)
    text = merge_broken_lines(text)
    text = remove_consecutive_repeated_lines(text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def remove_page_numbers(text: str) -> str:
    text = re.sub(r"第\s*\d+\s*页\s*/\s*共\s*\d+\s*页", "", text)
    text = re.sub(r"^\s*[-–]?\s*\d+\s*[-–]?\s*$", "", text, flags=re.MULTILINE)
    return text


def normalize_units(text: str) -> str:
    return re.sub(r"(\d+(?:\.\d+)?)\s+(mm|cm|m|kg|g|MPa|Pa|℃|%)\b", r"\1\2", text)


def merge_broken_lines(text: str) -> str:
    lines = text.split("\n")
    merged: list[str] = []
    for line in lines:
        stripped = line.strip()
        if (
            merged
            and stripped
            and not merged[-1].endswith(
                ("#", "|", "。", "；", "：", ":", ".", "!", "?", "！", "？")
            )
            and not stripped.startswith(("#", "|", "-", "*", ">", "!", "["))
        ):
            merged[-1] = merged[-1] + stripped
        else:
            merged.append(line.rstrip())
    return "\n".join(merged)


def remove_consecutive_repeated_lines(text: str) -> str:
    output: list[str] = []
    previous = None
    for line in text.split("\n"):
        normalized = line.strip()
        if normalized and normalized == previous:
            continue
        output.append(line)
        if normalized:
            previous = normalized
    return "\n".join(output)
