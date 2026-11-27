from app.services.report_generator import ReportGenerator
from app.services.metrics_calculator import MetricsCalculator
from app.models.schemas import BenchmarkRun, BenchmarkOverallMetrics, ReviewerMetrics


def test_report_generator_markdown_content(sample_pr):
    run = BenchmarkRun(
        id="bench-test-99",
        pr_id=sample_pr.id,
        repo_url=sample_pr.repo_url,
        pr_number=sample_pr.pr_number,
        pr_title=sample_pr.title,
        reviewers_executed=["security", "bug-detection"],
        execution_times={"security": 0.5, "bug-detection": 0.6},
        findings=[],
        reviewer_metrics={
            "security": ReviewerMetrics(
                reviewer_id="security",
                reviewer_name="Security Reviewer",
                total_findings=2,
                confirmed_count=2,
                precision=1.0,
                recall=1.0,
                f1_score=1.0,
                execution_time_seconds=0.5,
                has_ground_truth=True,
            )
        },
        overall_metrics=BenchmarkOverallMetrics(
            total_reviewers=1,
            total_findings=2,
            total_confirmed=2,
            average_precision=1.0,
            average_recall=1.0,
            average_execution_time_seconds=0.5,
        ),
    )

    report_md = ReportGenerator.generate_markdown_report(run, sample_pr, [])
    assert "# AI Review Benchmark - Evaluation Report" in report_md
    assert "bench-test-99" in report_md
    assert "Security Reviewer" in report_md
    assert "Proofline Self-Review" in report_md
    assert "Testing Methodology" in report_md
