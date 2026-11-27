from app.models.schemas import Finding, FindingSeverity, FindingCategory, VerificationStatus, GroundTruthFinding
from app.services.metrics_calculator import MetricsCalculator


def test_metrics_calculation_with_ground_truth():
    gt = [
        GroundTruthFinding(
            id="gt-1",
            file_path="app.py",
            line_number=5,
            title="Bug 1",
            description="First bug",
            category=FindingCategory.BUG,
            severity=FindingSeverity.HIGH,
        ),
        GroundTruthFinding(
            id="gt-2",
            file_path="app.py",
            line_number=15,
            title="Bug 2",
            description="Second bug",
            category=FindingCategory.BUG,
            severity=FindingSeverity.HIGH,
        ),
    ]

    findings = [
        # Reviewer 1: 1 confirmed (matching gt-1), 1 false positive
        Finding(
            id="f1",
            benchmark_run_id="run-1",
            reviewer_id="rev-1",
            reviewer_name="Reviewer One",
            file_path="app.py",
            line_number=5,
            title="Bug 1",
            description="Found bug 1",
            severity=FindingSeverity.HIGH,
            category=FindingCategory.BUG,
            verification_status=VerificationStatus.CONFIRMED,
        ),
        Finding(
            id="f2",
            benchmark_run_id="run-1",
            reviewer_id="rev-1",
            reviewer_name="Reviewer One",
            file_path="app.py",
            line_number=25,
            title="False positive",
            description="Not a bug",
            severity=FindingSeverity.LOW,
            category=FindingCategory.BUG,
            verification_status=VerificationStatus.FALSE_POSITIVE,
        ),
    ]

    metrics = MetricsCalculator.calculate_reviewer_metrics(
        reviewer_id="rev-1",
        reviewer_name="Reviewer One",
        findings=findings,
        execution_time=1.2,
        ground_truth=gt,
    )

    assert metrics.total_findings == 2
    assert metrics.confirmed_count == 1
    assert metrics.false_positive_count == 1
    # Precision = 1 / (1 + 1) = 0.5
    assert metrics.precision == 0.5
    # Recall = 1 / 2 = 0.5
    assert metrics.recall == 0.5
    # F1 = 2 * (0.5 * 0.5) / (0.5 + 0.5) = 0.5
    assert metrics.f1_score == 0.5
    assert metrics.has_ground_truth is True


def test_metrics_calculation_without_ground_truth():
    findings = [
        Finding(
            id="f1",
            benchmark_run_id="run-1",
            reviewer_id="rev-2",
            reviewer_name="Reviewer Two",
            file_path="unknown.py",
            line_number=10,
            title="Issue",
            description="Some finding",
            severity=FindingSeverity.MEDIUM,
            category=FindingCategory.QUALITY,
            verification_status=VerificationStatus.CONFIRMED,
        )
    ]

    metrics = MetricsCalculator.calculate_reviewer_metrics(
        reviewer_id="rev-2",
        reviewer_name="Reviewer Two",
        findings=findings,
        execution_time=0.8,
        ground_truth=None,
    )

    assert metrics.total_findings == 1
    assert metrics.confirmed_count == 1
    assert metrics.precision == 1.0
    # Recall & F1 should be None (not 0.0) when no ground truth exists!
    assert metrics.recall is None
    assert metrics.f1_score is None
    assert metrics.has_ground_truth is False
