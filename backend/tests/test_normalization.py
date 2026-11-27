import pytest
from app.reviewers.base import DEFAULT_REVIEWER_CONFIGS
from app.reviewers import create_reviewer
from app.models.schemas import FindingSeverity, FindingCategory, VerificationStatus


def test_finding_normalization(sample_pr):
    reviewer = create_reviewer(DEFAULT_REVIEWER_CONFIGS[0])
    raw_items = [
        {
            "file_path": "app.py",
            "line_number": 4,
            "title": "Secret Exposure",
            "description": "Hardcoded key found",
            "severity": "CRITICAL",  # uppercase test
            "category": "SECURITY",  # uppercase test
            "suggested_fix": "Use env var",
            "confidence": 0.99,
        },
        {
            "file_path": "app.py",
            "line_number": "6",  # string line number test
            "title": "Mutable Arg",
            "description": "permissions=[] is mutable",
            "severity": "invalid_severity",  # fallback test
            "category": "invalid_cat",  # fallback test
            "confidence": "0.85",
        },
    ]

    normalized = reviewer.normalize_findings(raw_items, "test-run-123", sample_pr)
    assert len(normalized) == 2

    # Item 1 checks
    assert normalized[0].severity == FindingSeverity.CRITICAL
    assert normalized[0].category == FindingCategory.SECURITY
    assert normalized[0].line_number == 4
    assert normalized[0].verification_status == VerificationStatus.UNVERIFIED
    assert normalized[0].code_snippet is not None

    # Item 2 checks fallback values
    assert normalized[1].severity == FindingSeverity.MEDIUM
    assert normalized[1].category == FindingCategory.QUALITY
    assert normalized[1].line_number == 6
