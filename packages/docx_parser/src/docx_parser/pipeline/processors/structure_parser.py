from __future__ import annotations

JOB_GUIDE_SECTIONS = [
    (
        "1. 作业流程",
        ["准备工作", "领料清洗", "下料", "法兰", "支架安装", "风管安装", "质量检查", "测试"],
    ),
    ("2. 作业要领及标准", ["作业要领", "标准", "要求", "安装", "施工"]),
    ("3. 检查要领及标准", ["检查要领", "检查", "验收", "质量"]),
    ("4. 安全提示", ["安全提示", "安全", "注意事项"]),
    ("5. 重要提示", ["重要提示", "提示", "特别注意"]),
    ("6. 参考规范", ["参考规范", "规范", "标准号", "GB", "JGJ"]),
]


def parse_structure(
    cleaned_markdown: str, title: str, profile: str = "job-guide"
) -> dict[str, object]:
    buckets = {section: [] for section, _ in JOB_GUIDE_SECTIONS}
    current = "1. 作业流程"
    for raw_line in cleaned_markdown.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        matched = None
        for section, keywords in JOB_GUIDE_SECTIONS:
            if any(keyword in line for keyword in keywords):
                matched = section
                break
        if matched:
            current = matched
        buckets[current].append(line)

    sections = []
    for section, _ in JOB_GUIDE_SECTIONS:
        content = "\n".join(dedupe_preserve_order(buckets[section])).strip()
        sections.append({"title": section, "content": content})
    return {"title": title, "profile": profile, "sections": sections}


def structure_to_markdown(structure: dict[str, object]) -> str:
    lines = [
        f"# {structure['title']}",
        "",
        "## 文档信息",
        "",
        "| 字段 | 内容 |",
        "|---|---|",
        f"| 标题 | {structure['title']} |",
        "",
    ]
    for section in structure["sections"]:
        lines.append(f"## {section['title']}")
        lines.append("")
        content = str(section.get("content", "")).strip()
        lines.append(content if content else "_未从原文中识别到明确内容。_")
        lines.append("")
    return "\n".join(lines).strip() + "\n"


def dedupe_preserve_order(items: list[str]) -> list[str]:
    seen = set()
    output = []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        output.append(item)
    return output
