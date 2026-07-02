import json
from pathlib import Path

from document_parser import ParserSelectionSource, PreflightResult, RuleDocumentClassifier

DATASET_PATH = Path(__file__).parent / "fixtures" / "v0_4" / "classification_samples_v1.json"


def test_versioned_classification_dataset_has_stable_confusion_report() -> None:
    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    classifier = RuleDocumentClassifier()
    matrix = {
        "job_guide": {"job-guide": 0, "generic": 0},
        "generic": {"job-guide": 0, "generic": 0},
    }
    fallback_count = 0
    for sample in dataset["samples"]:
        result = classifier.classify(
            PreflightResult(
                format=str(sample["format"]),
                content_features={
                    "title": sample["title"],
                    "heading_samples": sample["headings"],
                    "table_count": sample["table_count"],
                },
                sampled_text=str(sample["sampled_text"]),
            )
        )
        matrix[sample["label"]][result.parser_id] += 1
        fallback_count += result.source is ParserSelectionSource.FALLBACK
    assert matrix == {
        "job_guide": {"job-guide": 1, "generic": 1},
        "generic": {"job-guide": 0, "generic": 6},
    }
    assert fallback_count == 7
