from typing import List, Dict, Optional
from app.models.schemas import (
    Finding,
    VerificationStatus,
    ReviewerMetrics,
    BenchmarkOverallMetrics,
    GroundTruthFinding,
)


class MetricsCalculator:
    @staticmethod
    def calculate_reviewer_metrics(
        reviewer_id: str,
        reviewer_name: str,
        findings: List[Finding],
        execution_time: float = 0.0,
        ground_truth: Optional[List[GroundTruthFinding]] = None,
    ) -> ReviewerMetrics:
        rev_findings = [f for f in findings if f.reviewer_id == reviewer_id]

        total = len(rev_findings)
        confirmed = sum(1 for f in rev_findings if f.verification_status == VerificationStatus.CONFIRMED)
        false_positives = sum(1 for f in rev_findings if f.verification_status == VerificationStatus.FALSE_POSITIVE)
        duplicates = sum(1 for f in rev_findings if f.verification_status == VerificationStatus.DUPLICATE)
        unverified = sum(1 for f in rev_findings if f.verification_status == VerificationStatus.UNVERIFIED)

        # Precision calculation
        evaluated_count = confirmed + false_positives
        precision = round(confirmed / evaluated_count, 4) if evaluated_count > 0 else 0.0

        # Recall & F1 calculation
        recall: Optional[float] = None
        f1_score: Optional[float] = None
        false_negatives: Optional[int] = None
        has_gt = bool(ground_truth and len(ground_truth) > 0)

        if has_gt and ground_truth:
            total_gt = len(ground_truth)
            # Count how many distinct ground truth items this reviewer caught
            caught_gt_ids = set()
            for f in rev_findings:
                if f.verification_status == VerificationStatus.CONFIRMED:
                    for gt in ground_truth:
                        if gt.file_path == f.file_path and abs(gt.line_number - f.line_number) <= 3:
                            caught_gt_ids.add(gt.id)

            true_positives = len(caught_gt_ids)
            false_negatives = total_gt - true_positives
            recall = round(true_positives / total_gt, 4) if total_gt > 0 else 0.0
            if precision + recall > 0:
                f1_score = round(2 * (precision * recall) / (precision + recall), 4)
            else:
                f1_score = 0.0

        # Severity breakdown
        sev_breakdown = {}
        for f in rev_findings:
            sev_key = f.severity.value
            sev_breakdown[sev_key] = sev_breakdown.get(sev_key, 0) + 1

        # Category breakdown
        cat_breakdown = {}
        for f in rev_findings:
            cat_key = f.category.value
            cat_breakdown[cat_key] = cat_breakdown.get(cat_key, 0) + 1

        return ReviewerMetrics(
            reviewer_id=reviewer_id,
            reviewer_name=reviewer_name,
            total_findings=total,
            confirmed_count=confirmed,
            true_positive_count=confirmed,
            false_positive_count=false_positives,
            false_negative_count=false_negatives,
            duplicate_count=duplicates,
            unverified_count=unverified,
            precision=precision,
            recall=recall,
            f1_score=f1_score,
            execution_time_seconds=execution_time,
            has_ground_truth=has_gt,
            severity_breakdown=sev_breakdown,
            category_breakdown=cat_breakdown,
        )

    @staticmethod
    def calculate_all_reviewer_metrics(
        findings: List[Finding],
        execution_times: Dict[str, float],
        ground_truth: Optional[List[GroundTruthFinding]] = None,
    ) -> Dict[str, ReviewerMetrics]:
        # Group by reviewer
        reviewers_seen: Dict[str, str] = {}
        for f in findings:
            reviewers_seen[f.reviewer_id] = f.reviewer_name

        metrics: Dict[str, ReviewerMetrics] = {}
        for r_id, r_name in reviewers_seen.items():
            exec_time = execution_times.get(r_id, 0.0)
            metrics[r_id] = MetricsCalculator.calculate_reviewer_metrics(
                reviewer_id=r_id,
                reviewer_name=r_name,
                findings=findings,
                execution_time=exec_time,
                ground_truth=ground_truth,
            )

        return metrics

    @staticmethod
    def calculate_overall_metrics(
        reviewer_metrics: Dict[str, ReviewerMetrics],
    ) -> BenchmarkOverallMetrics:
        if not reviewer_metrics:
            return BenchmarkOverallMetrics()

        total_reviewers = len(reviewer_metrics)
        total_findings = sum(m.total_findings for m in reviewer_metrics.values())
        total_confirmed = sum(m.confirmed_count for m in reviewer_metrics.values())
        total_fp = sum(m.false_positive_count for m in reviewer_metrics.values())
        total_dup = sum(m.duplicate_count for m in reviewer_metrics.values())
        total_unver = sum(m.unverified_count for m in reviewer_metrics.values())

        precisions = [m.precision for m in reviewer_metrics.values() if m.total_findings > 0]
        avg_precision = round(sum(precisions) / len(precisions), 4) if precisions else 0.0

        recalls = [m.recall for m in reviewer_metrics.values() if m.recall is not None]
        avg_recall = round(sum(recalls) / len(recalls), 4) if recalls else None

        times = [m.execution_time_seconds for m in reviewer_metrics.values()]
        avg_time = round(sum(times) / len(times), 3) if times else 0.0

        fastest = min(reviewer_metrics.values(), key=lambda m: m.execution_time_seconds).reviewer_name if times else None
        highest_prec = max(reviewer_metrics.values(), key=lambda m: m.precision).reviewer_name if precisions else None

        return BenchmarkOverallMetrics(
            total_reviewers=total_reviewers,
            total_findings=total_findings,
            total_confirmed=total_confirmed,
            total_false_positives=total_fp,
            total_duplicates=total_dup,
            total_unverified=total_unver,
            average_precision=avg_precision,
            average_recall=avg_recall,
            average_execution_time_seconds=avg_time,
            fastest_reviewer=fastest,
            highest_precision_reviewer=highest_prec,
        )
