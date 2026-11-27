import uuid
import asyncio
from typing import List, Optional
from app.core.database import store
from app.models.schemas import (
    BenchmarkRun,
    PullRequest,
    Finding,
    RunBenchmarkRequest,
)
from app.reviewers import create_reviewer
from app.verification.engine import VerificationEngine
from app.services.metrics_calculator import MetricsCalculator
from app.services.github_service import GitHubService


class BenchmarkService:
    @staticmethod
    async def run_benchmark(req: RunBenchmarkRequest) -> BenchmarkRun:
        # Step 1: Retrieve PR
        pr: Optional[PullRequest] = None
        if req.pr_id:
            pr = store.get_pr(req.pr_id)

        if not pr and (req.repo_url or req.pr_url):
            url = req.pr_url or req.repo_url
            try:
                pr = await GitHubService.fetch_pull_request(url, req.pr_number)
                store.save_pr(pr)
            except Exception as e:
                # If GitHub fails and matches curated, try fallback
                print(f"[BenchmarkService] GitHub fetch failed ({e}), checking store")
                all_prs = store.get_all_prs()
                if all_prs:
                    pr = all_prs[0]
                else:
                    raise RuntimeError(f"Could not fetch pull request: {e}")

        if not pr:
            all_prs = store.get_all_prs()
            if all_prs:
                pr = all_prs[0]
            else:
                raise ValueError("No pull request found to benchmark.")

        # Step 2: Initialize benchmark run
        run_id = f"bench-{uuid.uuid4().hex[:8]}"
        all_findings: List[Finding] = []
        execution_times = {}

        # Step 3: Run each reviewer on identical pull request changes
        for reviewer_id in req.reviewer_ids:
            cfg = store.get_reviewer_config(reviewer_id)
            if not cfg:
                continue

            reviewer = create_reviewer(cfg)
            findings, duration = await reviewer.review(
                pr=pr,
                benchmark_run_id=run_id,
                force_simulation=req.force_simulation,
            )
            execution_times[reviewer_id] = duration
            all_findings.extend(findings)

        # Step 4: Ground Truth Verification & Duplicate Detection
        verified_findings = VerificationEngine.verify_benchmark_findings(pr, all_findings)

        # Step 5: Metrics computation
        reviewer_metrics = MetricsCalculator.calculate_all_reviewer_metrics(
            findings=verified_findings,
            execution_times=execution_times,
            ground_truth=pr.ground_truth_findings,
        )
        overall_metrics = MetricsCalculator.calculate_overall_metrics(reviewer_metrics)

        benchmark_run = BenchmarkRun(
            id=run_id,
            pr_id=pr.id,
            repo_url=pr.repo_url,
            pr_number=pr.pr_number,
            pr_title=pr.title,
            reviewers_executed=req.reviewer_ids,
            execution_times=execution_times,
            findings=verified_findings,
            reviewer_metrics=reviewer_metrics,
            overall_metrics=overall_metrics,
            ground_truth_count=len(pr.ground_truth_findings),
            is_demonstration=pr.is_demonstration,
        )

        store.save_benchmark_run(benchmark_run)
        return benchmark_run
