from __future__ import annotations

import html
import re

try:
    from bs4 import BeautifulSoup
except ImportError:  # pragma: no cover
    BeautifulSoup = None


def html_to_markdown(html_text: str) -> str:
    if BeautifulSoup is None:
        return simple_html_to_markdown(html_text)

    soup = BeautifulSoup(html_text, "html.parser")

    def convert_node(node) -> str:
        if getattr(node, "name", None) is None:
            return str(node)
        name = node.name.lower()
        text = "".join(convert_node(c) for c in node.children)
        if name in {"strong", "b"}:
            return f"**{text.strip()}**"
        if name in {"em", "i"}:
            return f"*{text.strip()}*"
        if name == "p":
            return text.strip() + "\n\n"
        if name in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            return f"{'#' * int(name[1])} {text.strip()}\n\n"
        if name == "br":
            return "\n"
        if name == "ul":
            return (
                "\n".join(
                    "- " + "".join(convert_node(c) for c in li.children).strip()
                    for li in node.find_all("li", recursive=False)
                )
                + "\n\n"
            )
        if name == "ol":
            return (
                "\n".join(
                    f"{idx}. " + "".join(convert_node(c) for c in li.children).strip()
                    for idx, li in enumerate(node.find_all("li", recursive=False), start=1)
                )
                + "\n\n"
            )
        if name == "img":
            src = node.get("src", "")
            alt = node.get("alt", "图片") or "图片"
            return f"![{alt}]({src})\n\n"
        if name == "table":
            return table_to_markdown(node, convert_node) + "\n\n"
        if name == "a":
            href = node.get("href", "")
            return f"[{text.strip()}]({href})" if href else text
        if name in {"body", "html", "div"}:
            return text
        if name == "li":
            return text.strip()
        return text

    md = "".join(convert_node(c) for c in soup.contents)
    md = html.unescape(md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    md = re.sub(r"[ \t]+\n", "\n", md)
    return md.strip() + "\n"


def table_to_markdown(table, convert_node=None) -> str:
    rows = []
    complex_table = False
    for tr in table.find_all("tr"):
        cells = tr.find_all(["th", "td"])
        if any(c.get("colspan") or c.get("rowspan") for c in cells):
            complex_table = True
        row = [cell_to_markdown(c, convert_node) for c in cells]
        if row:
            rows.append(row)
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    if complex_table or width > 4 or any("\n\n" in cell for row in rows for cell in row):
        return flatten_complex_table(rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    lines = [
        "| " + " | ".join(rows[0]) + " |",
        "| " + " | ".join(["---"] * width) + " |",
    ]
    for row in rows[1:]:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def cell_to_markdown(cell, convert_node=None) -> str:
    if convert_node is None:
        text = cell.get_text(" ", strip=True)
    else:
        text = "".join(convert_node(c) for c in cell.children)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return clean_cell_text(text.strip())


def flatten_complex_table(rows: list[list[str]]) -> str:
    blocks: list[str] = []
    seen_consecutive = None
    for row in rows:
        for cell in row:
            text = cell.strip()
            if not text or text == seen_consecutive:
                continue
            blocks.append(text)
            seen_consecutive = text
    return "\n\n".join(blocks)


def clean_cell_text(text: str) -> str:
    return text.replace("|", "\\|").strip()


def simple_html_to_markdown(html_text: str) -> str:
    text = html_text
    text = re.sub(
        r"<\s*img[^>]*src=[\"']([^\"']+)[\"'][^>]*>",
        lambda m: f"![图片]({m.group(1)})\n\n",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(r"<\s*br\s*/?\s*>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(
        r"<\s*h([1-6])[^>]*>(.*?)<\s*/\s*h\1\s*>",
        lambda m: "\n" + "#" * int(m.group(1)) + " " + strip_tags(m.group(2)).strip() + "\n\n",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    text = re.sub(
        r"<\s*p[^>]*>(.*?)<\s*/\s*p\s*>",
        lambda m: strip_tags(m.group(1)).strip() + "\n\n",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    text = strip_tags(text)
    text = html.unescape(text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def strip_tags(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text)
