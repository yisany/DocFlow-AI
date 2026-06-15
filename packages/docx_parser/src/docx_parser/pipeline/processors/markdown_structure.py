from __future__ import annotations

import re

WEAK_OVERVIEW_PATTERNS = [
    "本节介绍相关内容",
    "本章介绍相关内容",
    "本节主要介绍",
    "本章主要介绍",
    "包括以下内容",
]

SKIP_SECTION_WORDS = ["附录", "原始页面预览", "提取图片", "图片清单", "目录", "版本信息", "封面"]


def parse_markdown_heading_tree(markdown_text: str) -> list[dict[str, object]]:
    headings = parse_heading_nodes(markdown_text)
    roots: list[dict[str, object]] = []
    stack: list[dict[str, object]] = []
    for node in headings:
        node["children"] = []
        while stack and int(stack[-1]["level"]) >= int(node["level"]):
            stack.pop()
        if stack:
            stack[-1]["children"].append(node)
            node["parent"] = stack[-1]
        else:
            roots.append(node)
        stack.append(node)
    strip_parent_links(roots)
    return roots


def find_missing_parent_overviews(markdown_text: str) -> list[dict[str, object]]:
    issues = []
    for node in parse_heading_nodes(markdown_text):
        if (
            int(node.get("level") or 0) == 1
            or not node.get("has_children")
            or should_skip_section(str(node.get("section_path") or ""))
        ):
            continue
        if not normalize_overview_text(str(node.get("overview_text") or "")):
            issues.append(build_overview_issue("missing_parent_section_overview", node))
    return issues


def find_weak_parent_overviews(markdown_text: str) -> list[dict[str, object]]:
    issues = []
    for node in parse_heading_nodes(markdown_text):
        if (
            int(node.get("level") or 0) == 1
            or not node.get("has_children")
            or should_skip_section(str(node.get("section_path") or ""))
        ):
            continue
        overview_text = str(node.get("overview_text") or "")
        if overview_text.strip() and not has_effective_parent_overview(overview_text):
            issues.append(build_overview_issue("weak_parent_section_overview", node))
    return issues


def has_effective_parent_overview(body_text: str) -> bool:
    text = normalize_overview_text(body_text)
    if not text:
        return False
    if any(pattern in text for pattern in WEAK_OVERVIEW_PATTERNS):
        return False
    chinese_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
    ascii_chars = len(re.sub(r"\s+", "", re.sub(r"[\u4e00-\u9fff]", "", text)))
    if chinese_chars >= 20:
        return True
    return ascii_chars >= 40


def add_parent_section_overviews(markdown_text: str) -> tuple[str, dict[str, object]]:
    missing = find_missing_parent_overviews(markdown_text)
    if not missing:
        return markdown_text.rstrip() + "\n", build_markdown_structure_review(markdown_text)
    lines = markdown_text.splitlines()
    insertions: dict[int, str] = {}
    nodes_by_line = {int(node["line_index"]): node for node in parse_heading_nodes(markdown_text)}
    for issue in missing:
        node = nodes_by_line.get(int(issue["line_index"]))
        if not node:
            continue
        child_titles = [str(title) for title in node.get("child_titles", [])]
        overview = build_conservative_overview(str(node.get("title") or ""), child_titles)
        insertions[int(node["first_child_line_index"])] = overview
    output = []
    for idx, line in enumerate(lines):
        if idx in insertions:
            if output and output[-1].strip():
                output.append("")
            output.append(insertions[idx])
            output.append("")
        output.append(line)
    updated = "\n".join(output).rstrip() + "\n"
    review = build_markdown_structure_review(updated)
    review["statistics"]["inserted_parent_overviews"] = len(insertions)
    return updated, review


def build_markdown_structure_review(markdown_text: str) -> dict[str, object]:
    missing = find_missing_parent_overviews(markdown_text)
    weak = find_weak_parent_overviews(markdown_text)
    issues = missing + weak
    return {
        "passed": not issues,
        "score": max(0, 100 - len(missing) * 10 - len(weak) * 5),
        "summary": "Markdown 父级章节概览检查完成。",
        "statistics": {
            "missing_parent_overviews": len(missing),
            "weak_parent_overviews": len(weak),
            "unsupported_parent_overviews": 0,
            "inserted_parent_overviews": 0,
        },
        "issues": issues,
    }


def parse_heading_nodes(markdown_text: str) -> list[dict[str, object]]:
    lines = markdown_text.splitlines()
    heading_rows = []
    in_code = False
    headings_stack: list[tuple[int, str]] = []
    for idx, line in enumerate(lines):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if not match:
            continue
        level = len(match.group(1))
        title = match.group(2).strip()
        headings_stack = [item for item in headings_stack if item[0] < level]
        headings_stack.append((level, title))
        heading_rows.append(
            {
                "level": level,
                "title": title,
                "line_index": idx,
                "section_path": " / ".join(item[1] for item in headings_stack),
            }
        )
    nodes = []
    for pos, row in enumerate(heading_rows):
        next_same_or_higher = len(lines)
        first_child = None
        child_titles = []
        for later in heading_rows[pos + 1 :]:
            if int(later["level"]) <= int(row["level"]):
                next_same_or_higher = int(later["line_index"])
                break
            if first_child is None:
                first_child = int(later["line_index"])
            if int(later["level"]) == int(row["level"]) + 1:
                child_titles.append(str(later["title"]))
        overview_end = first_child if first_child is not None else next_same_or_higher
        overview_text = "\n".join(lines[int(row["line_index"]) + 1 : overview_end])
        node = dict(row)
        node.update(
            {
                "has_children": first_child is not None,
                "first_child_line_index": first_child,
                "end_line_index": next_same_or_higher,
                "overview_text": overview_text,
                "child_titles": child_titles,
            }
        )
        nodes.append(node)
    return nodes


def normalize_overview_text(body_text: str) -> str:
    lines = []
    in_code = False
    for line in str(body_text or "").splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if not stripped:
            continue
        if stripped.startswith("![") or stripped.startswith("<img"):
            continue
        if stripped.startswith("<!--") and stripped.endswith("-->"):
            continue
        if stripped.startswith("> **图片知识库说明**") or stripped.startswith("> **图片引用异常**"):
            continue
        if stripped.startswith(">"):
            continue
        if re.match(r"^\|[-:|\s]+\|$", stripped):
            continue
        if re.match(r"^[-*+]\s+", stripped):
            continue
        lines.append(stripped)
    return " ".join(lines).strip()


def build_conservative_overview(title: str, child_titles: list[str]) -> str:
    clean_titles = [clean_heading_title(item) for item in child_titles if clean_heading_title(item)]
    if not clean_titles:
        return f"本章围绕{clean_heading_title(title)}展开，用于归纳该章节的主要内容和控制要点。"
    listed = "、".join(clean_titles[:8])
    suffix = "等内容" if len(clean_titles) > 1 else "相关内容"
    return f"本章主要包括{listed}{suffix}，用于归纳该章节的主要业务范围、作业要求和控制要点。"


def clean_heading_title(title: str) -> str:
    text = re.sub(r"^\d+(\.\d+)*[\.、\s]*", "", str(title or "").strip())
    return text.strip()


def should_skip_section(section_path: str) -> bool:
    return any(word in section_path for word in SKIP_SECTION_WORDS)


def build_overview_issue(issue_type: str, node: dict[str, object]) -> dict[str, object]:
    is_missing = issue_type == "missing_parent_section_overview"
    return {
        "level": "warning",
        "type": issue_type,
        "section_title": node.get("title", ""),
        "section_path": node.get("section_path", ""),
        "line_index": node.get("line_index"),
        "first_child_line_index": node.get("first_child_line_index"),
        "message": "该非叶子标题下缺少父级章节概览。"
        if is_missing
        else "该父级章节概览过于空泛或检索价值较低。",
        "suggestion": "根据下属子标题和正文内容生成 1～3 句话的章节概览。",
    }


def strip_parent_links(nodes: list[dict[str, object]]) -> None:
    for node in nodes:
        node.pop("parent", None)
        strip_parent_links(node.get("children", []) or [])
