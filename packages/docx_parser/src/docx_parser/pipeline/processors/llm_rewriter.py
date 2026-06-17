from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - exercised when optional LLM support is absent
    OpenAI = None


@dataclass(frozen=True)
class LlmSettings:
    provider: str
    base_url: str
    model: str
    api_key: str


@dataclass(frozen=True)
class LlmRewriteResult:
    markdown_output: str
    quality_review: dict[str, object]
    fixed_markdown_output: str | None = None

    @property
    def final_markdown(self) -> str:
        return self.fixed_markdown_output or self.markdown_output


def rewrite_with_llm(
    cleaned_markdown: str,
    assets: list[dict[str, object]],
    pages: list[dict[str, object]],
    title: str,
    profile: str = "job-guide",
    enabled: bool = False,
) -> str | None:
    if not enabled:
        return None
    result = rewrite_with_llm_pipeline(
        cleaned_markdown=cleaned_markdown,
        assets=assets,
        pages=pages,
        title=title,
        profile=profile,
        enabled=enabled,
    )
    if result is None:
        return None
    return ensure_trailing_newline(result.final_markdown)


def rewrite_with_llm_pipeline(
    cleaned_markdown: str,
    assets: list[dict[str, object]],
    pages: list[dict[str, object]],
    title: str,
    profile: str = "job-guide",
    enabled: bool = False,
) -> LlmRewriteResult | None:
    if not enabled:
        return None
    if OpenAI is None:
        raise RuntimeError("启用 LLM 重组需要安装 openai 依赖")
    settings = load_llm_settings()
    document_meta = {"title": title, "profile": profile}
    rewrite_prompt = build_semantic_rewrite_prompt(
        document_meta=document_meta,
        cleaned_text=cleaned_markdown,
        figures_manifest=assets,
        pages_manifest=pages,
    )
    try:
        client = OpenAI(api_key=settings.api_key, base_url=settings.base_url)
        markdown_output = call_llm(
            client=client,
            model=settings.model,
            system_prompt="你是严谨的技术文档 Markdown 重组助手。",
            user_prompt=rewrite_prompt,
            temperature=0.2,
        )
        review_prompt = build_quality_review_prompt(
            document_meta=document_meta,
            cleaned_text=cleaned_markdown,
            figures_manifest=assets,
            pages_manifest=pages,
            markdown_output=markdown_output,
        )
        quality_review = parse_quality_review_json(
            call_llm(
                client=client,
                model=settings.model,
                system_prompt="你是严谨的技术文档 Markdown 转换质量审查助手。",
                user_prompt=review_prompt,
                temperature=0,
                response_format={"type": "json_object"},
            )
        )
        fixed_markdown_output = None
        if should_run_repair(quality_review):
            repair_prompt = build_repair_prompt(
                cleaned_text=cleaned_markdown,
                figures_manifest=assets,
                pages_manifest=pages,
                markdown_output=markdown_output,
                quality_review_json=quality_review,
            )
            fixed_markdown_output = call_llm(
                client=client,
                model=settings.model,
                system_prompt="你是严谨的技术文档 Markdown 局部修复助手。",
                user_prompt=repair_prompt,
                temperature=0.1,
            )
    except Exception as exc:
        raise RuntimeError(f"LLM 重组失败：{exc}") from exc
    return LlmRewriteResult(
        markdown_output=ensure_trailing_newline(markdown_output),
        quality_review=quality_review,
        fixed_markdown_output=ensure_trailing_newline(fixed_markdown_output)
        if fixed_markdown_output
        else None,
    )


def call_llm(
    client: OpenAI,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    response_format: dict[str, str] | None = None,
) -> str:
    kwargs = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
    }
    if response_format:
        kwargs["response_format"] = response_format
    response = client.chat.completions.create(**kwargs)
    return response.choices[0].message.content.strip()


def load_llm_settings(env_file: Path | None = Path(".env")) -> LlmSettings:
    values = load_llm_env_values(env_file)

    provider = get_required_llm_value(values, "LLM_PROVIDER").lower()
    if provider != "deepseek":
        raise ValueError("LLM_PROVIDER 当前仅支持 deepseek")
    base_url = get_required_llm_value(values, "LLM_BASE_URL")
    model = get_required_llm_value(values, "LLM_MODEL")
    api_key = get_required_llm_value(values, "LLM_API_KEY")
    return LlmSettings(
        provider=provider,
        base_url=base_url,
        model=model,
        api_key=api_key,
    )


def load_llm_enabled(env_file: Path | None = Path(".env")) -> bool:
    values = load_llm_env_values(env_file)
    return parse_bool(values.get("LLM_ENABLE"), default=False)


def load_llm_env_values(env_file: Path | None = Path(".env")) -> dict[str, str]:
    values = {}
    if env_file and env_file.exists():
        values.update(read_env_file(env_file))
    values.update({key: value for key, value in os.environ.items() if key.startswith("LLM_")})
    return values


def parse_bool(value: str | None, *, default: bool = False) -> bool:
    if value is None or not value.strip():
        return default
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "y", "on"}:
        return True
    if normalized in {"0", "false", "no", "n", "off"}:
        return False
    raise ValueError("LLM_ENABLE 必须为 True 或 False")


def get_required_llm_value(values: dict[str, str], key: str, default: str | None = None) -> str:
    value = values.get(key, default)
    if value is None or not value.strip():
        raise ValueError(
            "LLM 配置不完整：LLM_PROVIDER、LLM_BASE_URL、LLM_MODEL、LLM_API_KEY 均不能为空"
        )
    return value.strip()


def read_env_file(path: Path) -> dict[str, str]:
    values = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = strip_env_value(value.strip())
    return values


def strip_env_value(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def build_semantic_rewrite_prompt(
    document_meta: dict[str, object],
    cleaned_text: str,
    figures_manifest: list[dict[str, object]],
    pages_manifest: list[dict[str, object]],
) -> str:
    return render_prompt_template(
        "6_1_LLM语义重组.md",
        {
            "document_meta": document_meta,
            "cleaned_text": cleaned_text,
            "figures_manifest": figures_manifest,
            "pages_manifest": pages_manifest,
        },
    )


def build_quality_review_prompt(
    document_meta: dict[str, object],
    cleaned_text: str,
    figures_manifest: list[dict[str, object]],
    pages_manifest: list[dict[str, object]],
    markdown_output: str,
) -> str:
    return render_prompt_template(
        "6_2_LLM质量审查.md",
        {
            "document_meta": document_meta,
            "cleaned_text": cleaned_text,
            "figures_manifest": figures_manifest,
            "pages_manifest": pages_manifest,
            "markdown_output": markdown_output,
        },
    )


def build_repair_prompt(
    cleaned_text: str,
    figures_manifest: list[dict[str, object]],
    pages_manifest: list[dict[str, object]],
    markdown_output: str,
    quality_review_json: dict[str, object],
) -> str:
    return render_prompt_template(
        "6_3_LLM自动修复.md",
        {
            "cleaned_text": cleaned_text,
            "figures_manifest": figures_manifest,
            "pages_manifest": pages_manifest,
            "markdown_output": markdown_output,
            "quality_review_json": quality_review_json,
        },
    )


def render_prompt_template(template_name: str, values: dict[str, object]) -> str:
    template = read_prompt_template(prompt_template_path(template_name))
    for key, value in values.items():
        template = template.replace(f"{{{{{key}}}}}", prompt_value_to_text(value))
    return template


def read_prompt_template(path: Path) -> str:
    data = path.read_bytes()
    for encoding in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def prompt_template_path(template_name: str) -> Path:
    return Path(__file__).resolve().parents[2] / "prompts" / template_name


def prompt_value_to_text(value: object) -> str:
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False, indent=2)


def parse_quality_review_json(raw_text: str) -> dict[str, object]:
    text = extract_json_object_text(raw_text)
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("质量审查结果必须是 JSON 对象")
    data.setdefault("issues", [])
    return data


def extract_json_object_text(raw_text: str) -> str:
    text = raw_text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end < start:
        return text
    return text[start : end + 1]


def should_run_repair(quality_review: dict[str, object]) -> bool:
    return quality_review.get("passed") is False or bool(quality_review.get("issues"))


def ensure_trailing_newline(text: str) -> str:
    return text.rstrip() + "\n"


def build_prompt(
    cleaned_markdown: str,
    assets: list[dict[str, object]],
    pages: list[dict[str, object]],
    title: str,
    profile: str,
) -> str:
    assets_json = json.dumps(assets, ensure_ascii=False)
    pages_json = json.dumps(pages, ensure_ascii=False)
    return (
        "你是严谨的技术文档 Markdown 重组助手。\n\n"
        "任务：根据程序预处理后的清洗 Markdown、图片资源 manifest、页面截图 manifest，"
        "生成 README.md 的正文内容。\n"
        "不要逐页机械转换，不要照搬 Word 宽表格版式。"
        "请按文档语义重组为清晰、可搜索、可维护的 Markdown。\n\n"
        "硬性规则：\n"
        f'1. 必须以一级标题 "# {title}" 开头。\n'
        "2. 只输出 Markdown 正文，不要解释说明，不要使用代码围栏包裹输出。\n"
        "3. 不得编造原文不存在的技术要求、参数、编号、规范名称、图号、表号。\n"
        "4. 必须保留关键施工步骤、检查标准、安全提示、重要提示、参考规范。\n"
        "5. 对不确定内容，保留原文片段或使用中性表述，不要补写。\n"
        "6. 只能引用 assets manifest 中存在的 path，例如：![相关图示](assets/figure-01.png)。\n"
        "7. 不要生成“附录：原始页面预览”，不要生成“附录：提取图片”，这些附录由程序统一追加。\n"
        "8. 修复明显的断行、重复页眉页脚、页码、重复标题，但不要改变技术含义。\n"
        "9. 保留编号、尺寸、单位、图号、表号、规范名称、版本号，"
        "例如 500mm、3000mm、3/1000、GB50243-2016。\n\n"
        "推荐结构：\n"
        f"# {title}\n\n"
        "## 文档信息\n"
        "| 字段 | 内容 |\n"
        "|---|---|\n\n"
        "## 1. 作业流程\n\n"
        "## 2. 作业要领及标准\n\n"
        "## 3. 检查要领及标准\n\n"
        "## 4. 安全提示\n\n"
        "## 5. 重要提示\n\n"
        "## 6. 参考规范\n\n"
        "输入：\n"
        f"标题：{title}\n"
        f"Profile：{profile}\n"
        f"assets manifest：{assets_json}\n"
        f"pages manifest：{pages_json}\n\n"
        "清洗后的 Markdown：\n"
        f"{cleaned_markdown}"
    )
