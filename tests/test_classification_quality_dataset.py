import json
from pathlib import Path

from document_parser import (
    ClassificationSource,
    DocumentClassificationService,
    LlmClassifierConfig,
    LlmDocumentClassifier,
    PreflightResult,
    RuleDocumentClassifier,
)

DATASET_PATH = Path(__file__).parent / "fixtures" / "v0_4" / "classification_samples_v1.json"


class FixedLlmClient:
    def classify(self, prompt: str, timeout_seconds: float) -> str:
        return '{"document_type":"job_guide","confidence":0.91}'


def test_versioned_classification_dataset_has_stable_confusion_report() -> None:
    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    classifier = RuleDocumentClassifier()
    assert dataset["dataset_version"] == "v0.4-classification-samples:1"
    assert dataset["rule_version"] == classifier.config.rule_version
    assert len({sample["id"] for sample in dataset["samples"]}) == len(dataset["samples"])

    matrix = {
        "job_guide": {"job_guide": 0, "generic": 0},
        "generic": {"job_guide": 0, "generic": 0},
    }
    fallback_count = 0
    for sample in dataset["samples"]:
        result = classifier.classify(to_preflight(sample))
        matrix[sample["label"]][result.document_type] += 1
        fallback_count += result.source is ClassificationSource.FALLBACK

    assert matrix == {
        "job_guide": {"job_guide": 1, "generic": 1},
        "generic": {"job_guide": 0, "generic": 6},
    }
    assert fallback_count == 7


def test_low_confidence_dataset_sample_can_use_controlled_fake_llm() -> None:
    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    sample = next(item for item in dataset["samples"] if item["id"] == "empty_content")
    service = DocumentClassificationService(
        RuleDocumentClassifier(),
        LlmDocumentClassifier(FixedLlmClient(), LlmClassifierConfig(enabled=True)),
    )

    result = service.classify(to_preflight(sample))

    assert result.document_type == "job_guide"
    assert result.source is ClassificationSource.LLM


def to_preflight(sample: dict[str, object]) -> PreflightResult:
    return PreflightResult(
        format=str(sample["format"]),
        content_features={
            "title": sample["title"],
            "heading_samples": sample["headings"],
            "table_count": sample["table_count"],
        },
        sampled_text=str(sample["sampled_text"]),
    )
