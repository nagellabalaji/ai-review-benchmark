from app.models.schemas import Finding, FindingSeverity, FindingCategory, VerificationStatus
from app.services.duplicate_detector import DuplicateDetector


def test_duplicate_detection_cross_reviewers():
    f1 = Finding(
        id="find-1",
        benchmark_run_id="run-1",
        reviewer_id="bug-detection",
        reviewer_name="Bug Detection Reviewer",
        file_path="app/auth/jwt_handler.py",
        line_number=11,
        title="Mutable Default Argument in Function Signature",
        description="The parameter permissions=[] uses a mutable default list",
        severity=FindingSeverity.HIGH,
        category=FindingCategory.BUG,
    )

    f2 = Finding(
        id="find-2",
        benchmark_run_id="run-1",
        reviewer_id="code-quality",
        reviewer_name="Code Quality Reviewer",
        file_path="app/auth/jwt_handler.py",
        line_number=11,
        title="Python Anti-Pattern: Mutable Default Parameter",
        description="Default parameter permissions=[] is an anti-pattern that violates clean code",
        severity=FindingSeverity.MEDIUM,
        category=FindingCategory.QUALITY,
    )

    f3 = Finding(
        id="find-3",
        benchmark_run_id="run-1",
        reviewer_id="security",
        reviewer_name="Security Reviewer",
        file_path="app/auth/jwt_handler.py",
        line_number=35,
        title="None Algorithm Bypass",
        description="Token allows none algorithm",
        severity=FindingSeverity.CRITICAL,
        category=FindingCategory.SECURITY,
    )

    findings = [f1, f2, f3]
    result = DuplicateDetector.identify_duplicates(findings)

    assert result[0].verification_status == VerificationStatus.UNVERIFIED
    # Second finding should be identified as duplicate of the first
    assert result[1].verification_status == VerificationStatus.DUPLICATE
    assert result[1].duplicate_of_id == "find-1"
    # Third finding is distinct line and topic
    assert result[2].verification_status == VerificationStatus.UNVERIFIED
