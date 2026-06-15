from __future__ import annotations

import re
from pathlib import Path


def build_readme(
    body_markdown: str,
    source_name: str,
    assets: list[dict[str, object]] | None,
    pages: list[dict[str, object]],
    title: str,
) -> str:
    body = body_markdown.strip()
    if not body.startswith("# "):
        body = f"# {title}\n\n{body}"
    body = ensure_source_note(body, source_name)
    body = remove_existing_page_appendix(body)
    body = remove_existing_asset_appendix(body)
    assets = assets or []
    unreferenced_assets = [
        asset for asset in assets if asset.get("path") and str(asset["path"]) not in body
    ]
    if unreferenced_assets:
        appendix = ["## 附录：提取图片", ""]
        for asset in unreferenced_assets:
            asset_id = asset.get("id") or Path(str(asset["path"])).stem
            appendix.append(f"![{asset_id}]({asset['path']})")
            appendix.append("")
        body = body.rstrip() + "\n\n" + "\n".join(appendix).strip()
    return body.rstrip() + "\n"


def ensure_source_note(body: str, source_name: str) -> str:
    lines = body.splitlines()
    if any("来源文件" in line for line in lines[:6]):
        return body
    if lines and lines[0].startswith("# "):
        return "\n".join([lines[0], "", f"> 来源文件：`{source_name}`", *lines[1:]])
    return f"> 来源文件：`{source_name}`\n\n{body}"


def remove_existing_page_appendix(body: str) -> str:
    return re.split(r"\n##\s+附录：原始页面预览\s*\n", body, maxsplit=1)[0].rstrip()


def remove_existing_asset_appendix(body: str) -> str:
    return re.split(r"\n##\s+附录：提取图片\s*\n", body, maxsplit=1)[0].rstrip()
