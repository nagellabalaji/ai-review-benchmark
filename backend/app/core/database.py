import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from app.core.config import settings
from app.models.schemas import (
    PullRequest,
    BenchmarkRun,
    ReviewerConfig,
    ProoflineFeedbackItem,
    Finding,
)


class DataStore:
    def __init__(self, filepath: str = settings.DATA_STORAGE_PATH):
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)
        self._prs: Dict[str, PullRequest] = {}
        self._benchmark_runs: Dict[str, BenchmarkRun] = {}
        self._proofline_feedback: List[ProoflineFeedbackItem] = []
        self._reviewer_configs: Dict[str, ReviewerConfig] = {}
        self.load()

    def load(self):
        if not self.filepath.exists():
            self._init_defaults()
            self.save()
            return

        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                
            self._prs = {k: PullRequest(**v) for k, v in data.get("prs", {}).items()}
            self._benchmark_runs = {k: BenchmarkRun(**v) for k, v in data.get("benchmark_runs", {}).items()}
            self._proofline_feedback = [ProoflineFeedbackItem(**item) for item in data.get("proofline_feedback", [])]
            self._reviewer_configs = {k: ReviewerConfig(**v) for k, v in data.get("reviewer_configs", {}).items()}
        except Exception as e:
            print(f"[DataStore] Warning loading data store: {e}, reinitializing defaults")
            self._init_defaults()
            self.save()

    def save(self):
        data = {
            "prs": {k: v.model_dump() for k, v in self._prs.items()},
            "benchmark_runs": {k: v.model_dump() for k, v in self._benchmark_runs.items()},
            "proofline_feedback": [item.model_dump() for item in self._proofline_feedback],
            "reviewer_configs": {k: v.model_dump() for k, v in self._reviewer_configs.items()},
        }
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def _init_defaults(self):
        # We will populate default reviewer configs and proofline feedback items
        from app.reviewers.base import DEFAULT_REVIEWER_CONFIGS
        from app.datasets.curated_prs import CURATED_PRS
        from app.datasets.proofline_seed import SEED_PROOFLINE_FEEDBACK

        self._reviewer_configs = {cfg.id: cfg for cfg in DEFAULT_REVIEWER_CONFIGS}
        self._prs = {pr.id: pr for pr in CURATED_PRS}
        self._proofline_feedback = list(SEED_PROOFLINE_FEEDBACK)

    # PR Accessors
    def get_pr(self, pr_id: str) -> Optional[PullRequest]:
        return self._prs.get(pr_id)

    def get_all_prs(self) -> List[PullRequest]:
        return list(self._prs.values())

    def save_pr(self, pr: PullRequest):
        self._prs[pr.id] = pr
        self.save()

    # Benchmark Run Accessors
    def get_benchmark_run(self, run_id: str) -> Optional[BenchmarkRun]:
        return self._benchmark_runs.get(run_id)

    def get_all_benchmark_runs(self) -> List[BenchmarkRun]:
        return sorted(list(self._benchmark_runs.values()), key=lambda r: r.created_at, reverse=True)

    def save_benchmark_run(self, run: BenchmarkRun):
        self._benchmark_runs[run.id] = run
        self.save()

    def update_finding(self, run_id: str, finding_id: str, updates: Dict[str, Any]) -> Optional[Finding]:
        run = self.get_benchmark_run(run_id)
        if not run:
            return None
        
        target_finding = None
        for i, f in enumerate(run.findings):
            if f.id == finding_id:
                data = f.model_dump()
                data.update(updates)
                updated = Finding(**data)
                run.findings[i] = updated
                target_finding = updated
                break
        
        if target_finding:
            from app.services.metrics_calculator import MetricsCalculator
            pr = self.get_pr(run.pr_id)
            ground_truth = pr.ground_truth_findings if pr else []
            run.reviewer_metrics = MetricsCalculator.calculate_all_reviewer_metrics(
                findings=run.findings,
                execution_times=run.execution_times,
                ground_truth=ground_truth
            )
            run.overall_metrics = MetricsCalculator.calculate_overall_metrics(run.reviewer_metrics)
            self.save_benchmark_run(run)
            
        return target_finding

    # Reviewer Configs
    def get_reviewer_configs(self) -> List[ReviewerConfig]:
        return list(self._reviewer_configs.values())

    def get_reviewer_config(self, reviewer_id: str) -> Optional[ReviewerConfig]:
        return self._reviewer_configs.get(reviewer_id)

    def save_reviewer_config(self, config: ReviewerConfig):
        self._reviewer_configs[config.id] = config
        self.save()

    # Proofline Feedback Accessors
    def get_proofline_feedback(self) -> List[ProoflineFeedbackItem]:
        return self._proofline_feedback

    def add_proofline_feedback(self, item: ProoflineFeedbackItem):
        self._proofline_feedback.append(item)
        self.save()

    def update_proofline_feedback(self, item_id: str, updates: Dict[str, Any]) -> Optional[ProoflineFeedbackItem]:
        for i, item in enumerate(self._proofline_feedback):
            if item.id == item_id:
                data = item.model_dump()
                data.update(updates)
                updated = ProoflineFeedbackItem(**data)
                self._proofline_feedback[i] = updated
                self.save()
                return updated
        return None


# Global datastore singleton
store = DataStore()
