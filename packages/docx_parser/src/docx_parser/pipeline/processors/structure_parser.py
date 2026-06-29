from docx_parser.pipeline.processors.profiles import JobGuideProcessor


def parse_structure(
    cleaned_markdown: str, title: str, profile: str = "job-guide"
) -> dict[str, object]:
    if profile != "job-guide":
        raise ValueError("legacy structure parser only supports job-guide")
    return JobGuideProcessor().build_structure(cleaned_markdown, title)


def structure_to_markdown(structure: dict[str, object]) -> str:
    return JobGuideProcessor().render_markdown(structure)


def dedupe_preserve_order(items: list[str]) -> list[str]:
    seen = set()
    output = []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        output.append(item)
    return output
