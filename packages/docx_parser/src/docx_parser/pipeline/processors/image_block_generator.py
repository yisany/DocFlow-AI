from __future__ import annotations

from pathlib import Path

TYPE_LABELS = {
    "table": "表格截图",
    "diagram": "技术示意图",
    "photo": "现场/实物照片",
    "flowchart": "流程图",
    "chart": "图表",
    "mixed": "复合图片",
}


def build_image_knowledge_blocks(
    image_refs: list[dict[str, object]],
    image_vision_results: list[dict[str, object]],
    image_decisions: list[dict[str, object]],
) -> list[dict[str, object]]:
    refs_by_id = {item.get("ref_id"): item for item in image_refs if isinstance(item, dict)}
    vision_by_path = {
        normalize_path(str(item.get("path") or "")): item
        for item in image_vision_results
        if isinstance(item, dict)
    }
    blocks = []
    for decision in image_decisions:
        ref = refs_by_id.get(decision.get("ref_id"), {})
        path = normalize_path(
            str(decision.get("path") or ref.get("normalized_path") or ref.get("path") or "")
        )
        vision = vision_by_path.get(path, {})
        block_type = str(decision.get("block_type") or "none")
        if block_type == "exception" and decision.get("needs_human_review"):
            markdown = build_exception_block(ref, decision)
        else:
            markdown = ""
        blocks.append(
            {
                "ref_id": decision.get("ref_id", ""),
                "path": path,
                "block_type": block_type if markdown else "none",
                "markdown": markdown,
                "description": str(vision.get("visual_summary") or "").strip(),
                "keywords": normalize_keywords(vision.get("detected_objects", [])),
            }
        )
    return blocks


def build_knowledge_block(
    ref: dict[str, object], vision: dict[str, object], decision: dict[str, object]
) -> str:
    image_type = TYPE_LABELS.get(
        str(decision.get("final_type") or "unknown"), str(decision.get("final_type") or "unknown")
    )
    section = str(ref.get("section_path") or "未识别")
    path = normalize_path(
        str(decision.get("path") or ref.get("normalized_path") or ref.get("path") or "")
    )
    description = str(
        vision.get("visual_summary")
        or ref.get("caption")
        or "该图片与当前章节相关，保留原图路径用于知识库回链。"
    ).strip()
    keywords = normalize_keywords(vision.get("detected_objects", []))
    if not keywords:
        keywords = [word for word in [str(ref.get("caption") or ""), Path(path).stem] if word]
    lines = [
        "> **图片知识库说明**",
        ">",
        f"> - 图片类型：{image_type}",
        f"> - 所属章节：{section}",
        f"> - 图片内容：{single_line(description)}",
        f"> - 业务含义：用于补充说明“{section}”相关内容，便于知识库检索和原图回链。",
        "> - 关键要点：",
        f">   - {single_line(description)}",
        f"> - 检索关键词：{'、'.join(keywords)}",
        f"> - 原图路径：{path}",
    ]
    return "\n".join(lines)


def build_exception_block(ref: dict[str, object], decision: dict[str, object]) -> str:
    issue_text = (
        "；".join(
            str(issue.get("message") or issue.get("type") or "")
            for issue in decision.get("issues", []) or []
            if isinstance(issue, dict)
        )
        or "图片内容与当前章节疑似不匹配。"
    )
    return "\n".join(
        [
            "> **图片引用异常**",
            ">",
            "> 当前图片疑似与所在章节不匹配，暂不参与向量化。",
            ">",
            f"> - 当前章节：{ref.get('section_path') or '未识别'}",
            f"> - 图片路径：{decision.get('path') or ref.get('path') or ''}",
            f"> - 问题：{single_line(issue_text)}",
            "> - 处理建议：需人工复核图片引用关系。",
        ]
    )


def normalize_keywords(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    keywords = []
    for item in value:
        text = single_line(keyword_text(item))
        if text and text not in keywords:
            keywords.append(text)
    return keywords


def keyword_text(value: object) -> str:
    if isinstance(value, dict):
        for key in ("object", "name", "title"):
            if value.get(key):
                return str(value.get(key))
        return str(value.get("description") or "")
    return str(value or "")


def single_line(text: str) -> str:
    return " ".join(str(text or "").split())


def normalize_path(path: str) -> str:
    return path.strip().replace("\\", "/").removeprefix("./")
