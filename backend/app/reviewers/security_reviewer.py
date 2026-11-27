import time
from typing import List, Tuple
from app.models.schemas import PullRequest, Finding, ReviewerConfig
from app.reviewers.base import BaseReviewer
from app.reviewers.llm_client import LLMClient
from app.core.config import settings


class SecurityReviewer(BaseReviewer):
    async def review(
        self, pr: PullRequest, benchmark_run_id: str, force_simulation: bool = False
    ) -> Tuple[List[Finding], float]:
        start_time = time.perf_counter()

        use_live_api = bool(settings.OPENAI_API_KEY) and not force_simulation

        if use_live_api:
            try:
                user_prompt = self.build_review_prompt(pr)
                raw_response = await LLMClient.call_openai(
                    system_prompt=self.config.system_prompt,
                    user_prompt=user_prompt,
                    model=self.config.model_name,
                    temperature=self.config.temperature,
                )
                items = self.extract_json_payload(raw_response)
            except Exception as e:
                print(f"[SecurityReviewer] Live API error: {e}, falling back to simulation engine")
                items = await LLMClient.simulate_review_findings(self.config, pr)
        else:
            items = await LLMClient.simulate_review_findings(self.config, pr)

        findings = self.normalize_findings(items, benchmark_run_id, pr)
        duration = round(time.perf_counter() - start_time, 3)
        return findings, duration
