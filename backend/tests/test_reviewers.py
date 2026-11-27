import pytest
from app.reviewers.base import BaseReviewer
from app.reviewers import create_reviewer, DEFAULT_REVIEWER_CONFIGS
from app.models.schemas import PullRequest, FindingSeverity, FindingCategory


@pytest.mark.asyncio
async def test_reviewer_creation_and_execution(sample_pr):
    configs = {c.id: c for c in DEFAULT_REVIEWER_CONFIGS}
    
    # 1. Security Reviewer
    sec_rev = create_reviewer(configs["security"])
    sec_findings, sec_time = await sec_rev.review(sample_pr, benchmark_run_id="run-test", force_simulation=True)
    assert len(sec_findings) > 0
    assert sec_time >= 0.0
    assert any(f.category == FindingCategory.SECURITY for f in sec_findings)

    # 2. Bug Detection Reviewer
    bug_rev = create_reviewer(configs["bug-detection"])
    bug_findings, bug_time = await bug_rev.review(sample_pr, benchmark_run_id="run-test", force_simulation=True)
    assert len(bug_findings) > 0
    assert any(f.category == FindingCategory.BUG for f in bug_findings)

    # 3. Code Quality Reviewer
    qual_rev = create_reviewer(configs["code-quality"])
    qual_findings, qual_time = await qual_rev.review(sample_pr, benchmark_run_id="run-test", force_simulation=True)
    assert len(qual_findings) > 0
    assert any(f.category in [FindingCategory.QUALITY, FindingCategory.STYLE] for f in qual_findings)


def test_extract_json_payload_from_markdown():
    markdown_wrapped = """Here is my review:
```json
[
  {
    "file_path": "app.py",
    "line_number": 10,
    "title": "Bug found",
    "description": "Critical null pointer",
    "severity": "critical",
    "category": "bug",
    "suggested_fix": "Add check",
    "confidence": 0.95
  }
]
```
Hope this helps!"""
    extracted = BaseReviewer.extract_json_payload(markdown_wrapped)
    assert len(extracted) == 1
    assert extracted[0]["title"] == "Bug found"
    assert extracted[0]["line_number"] == 10


def test_extract_json_payload_direct_array():
    direct = '[{"file_path": "main.py", "line_number": 5, "title": "Style issue", "severity": "low", "category": "style"}]'
    extracted = BaseReviewer.extract_json_payload(direct)
    assert len(extracted) == 1
    assert extracted[0]["file_path"] == "main.py"


def test_extract_json_payload_invalid():
    invalid = "I did not find any issues in this file."
    extracted = BaseReviewer.extract_json_payload(invalid)
    assert extracted == []
