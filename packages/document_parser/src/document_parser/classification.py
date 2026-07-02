import json
import re
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from document_parser.routing import ParserSelection, ParserSelectionSource, PreflightResult


class ClassificationEvidence(StrEnum):
    TITLE_JOB_GUIDE = "title_job_guide"
    PROCEDURE_SECTION = "procedure_section"
    STANDARD_SECTION = "standard_section"
    SAFETY_SECTION = "safety_section"
    NUMBERED_STEPS = "numbered_steps"
    STRUCTURED_TABLE = "structured_table"
    CONFLICTING_MEETING_TERMS = "conflicting_meeting_terms"
    LLM_CONTROLLED_RESULT = "llm_controlled_result"


@dataclass(frozen=True, slots=True)
class RuleClassifierConfig:
    confidence_threshold: float = 0.75
    classifier_version: str = "rule-classifier:1"
    rule_version: str = "job-guide-rules:1"

    def __post_init__(self) -> None:
        if not 0.0 < self.confidence_threshold <= 1.0:
            raise ValueError("confidence_threshold must be between 0 and 1")


class RuleDocumentClassifier:
    def __init__(self, config: RuleClassifierConfig | None = None) -> None:
        self.config = config or RuleClassifierConfig()

    def classify(self, preflight: PreflightResult) -> ParserSelection:
        title = str(preflight.content_features.get("title", ""))
        headings = preflight.content_features.get("heading_samples", ())
        heading_text = "\n".join(str(item) for item in headings)
        sample = f"{title}\n{heading_text}\n{preflight.sampled_text}"
        evidence: list[ClassificationEvidence] = []
        score = 0.0

        if "作业指导书" in title or "作业指导书" in heading_text:
            evidence.append(ClassificationEvidence.TITLE_JOB_GUIDE)
            score += 0.45
        if re.search(r"作业流程|准备工作|施工步骤", sample):
            evidence.append(ClassificationEvidence.PROCEDURE_SECTION)
            score += 0.2
        if re.search(r"作业要领|检查要领|质量标准|验收标准", sample):
            evidence.append(ClassificationEvidence.STANDARD_SECTION)
            score += 0.15
        if re.search(r"安全提示|安全注意", sample):
            evidence.append(ClassificationEvidence.SAFETY_SECTION)
            score += 0.1
        if re.search(r"(?:^|\n)\s*(?:\d+[.)、]|步骤\s*\d+)", sample):
            evidence.append(ClassificationEvidence.NUMBERED_STEPS)
            score += 0.1
        if int(preflight.content_features.get("table_count", 0) or 0) > 0:
            evidence.append(ClassificationEvidence.STRUCTURED_TABLE)
            score += 0.05
        if re.search(r"会议纪要|参会人员|会议时间", sample):
            evidence.append(ClassificationEvidence.CONFLICTING_MEETING_TERMS)
            score -= 0.45

        score = max(0.0, min(score, 1.0))
        if score >= self.config.confidence_threshold:
            return ParserSelection(
                parser_id="job-guide",
                confidence=score,
                source=ParserSelectionSource.RULE,
                evidence=tuple(evidence),
                classifier_version=self.config.classifier_version,
            )
        return ParserSelection(
            parser_id="generic",
            confidence=max(0.5, 1.0 - score),
            source=ParserSelectionSource.FALLBACK,
            evidence=tuple(evidence),
            classifier_version=self.config.classifier_version,
        )


class LlmClassificationClient(Protocol):
    def classify(self, prompt: str, timeout_seconds: float) -> str: ...


@dataclass(frozen=True, slots=True)
class LlmClassifierConfig:
    enabled: bool = False
    confidence_threshold: float = 0.8
    timeout_seconds: float = 10.0
    adapter_version: str = "llm-classifier-adapter:1"
    prompt_version: str = "document-classification-prompt:1"
    allowed_parser_ids: frozenset[str] = frozenset({"job-guide", "generic"})

    def __post_init__(self) -> None:
        if not 0.0 < self.confidence_threshold <= 1.0:
            raise ValueError("confidence_threshold must be between 0 and 1")
        if self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")


class LlmDocumentClassifier:
    def __init__(
        self,
        client: LlmClassificationClient | None,
        config: LlmClassifierConfig | None = None,
    ) -> None:
        self.client = client
        self.config = config or LlmClassifierConfig()

    def classify(self, preflight: PreflightResult) -> ParserSelection | None:
        if not self.config.enabled or self.client is None:
            return None
        prompt = _build_classification_prompt(preflight, self.config.prompt_version)
        try:
            payload = json.loads(self.client.classify(prompt, self.config.timeout_seconds))
            parser_id = payload["parser_id"]
            confidence = float(payload["confidence"])
        except (
            KeyError,
            TypeError,
            ValueError,
            json.JSONDecodeError,
            TimeoutError,
            OSError,
            RuntimeError,
        ):
            return None
        if parser_id not in self.config.allowed_parser_ids:
            return None
        if not 0.0 <= confidence <= 1.0 or confidence < self.config.confidence_threshold:
            return None
        return ParserSelection(
            parser_id=parser_id,
            confidence=confidence,
            source=ParserSelectionSource.LLM,
            evidence=(ClassificationEvidence.LLM_CONTROLLED_RESULT,),
            classifier_version=self.config.adapter_version,
        )


class DocumentClassificationService:
    def __init__(
        self,
        rule_classifier: RuleDocumentClassifier,
        llm_classifier: LlmDocumentClassifier | None = None,
    ) -> None:
        self.rule_classifier = rule_classifier
        self.llm_classifier = llm_classifier

    def classify(self, preflight: PreflightResult) -> ParserSelection:
        rule_result = self.rule_classifier.classify(preflight)
        if rule_result.source is ParserSelectionSource.RULE:
            return rule_result
        if self.llm_classifier is not None:
            llm_result = self.llm_classifier.classify(preflight)
            if llm_result is not None:
                return llm_result
        return rule_result


def _build_classification_prompt(preflight: PreflightResult, prompt_version: str) -> str:
    features = {
        "format": preflight.format,
        "title": preflight.content_features.get("title", ""),
        "heading_samples": preflight.content_features.get("heading_samples", ()),
        "table_count": preflight.content_features.get("table_count", 0),
        "sampled_text": preflight.sampled_text,
    }
    return (
        f"prompt_version={prompt_version}\n"
        "Select parser_id job-guide or generic. Return JSON with parser_id and confidence.\n"
        f"features={json.dumps(features, ensure_ascii=False)}"
    )
