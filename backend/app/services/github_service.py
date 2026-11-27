import re
import httpx
from typing import Optional, Tuple, Dict, Any, List
from app.core.config import settings
from app.models.schemas import PullRequest, ChangedFile
from app.utils.diff_parser import DiffParser


class GitHubAPIError(Exception):
    pass


class GitHubRateLimitExceeded(GitHubAPIError):
    pass


class GitHubService:
    @staticmethod
    def parse_pr_identifier(url_or_repo: str, pr_number: Optional[int] = None) -> Tuple[str, str, int]:
        """
        Parses repo URL / PR URL / strings into (owner, repo, pr_number).
        Supports:
          - https://github.com/owner/repo/pull/42
          - https://github.com/owner/repo
          - owner/repo
        """
        url = url_or_repo.strip()
        # Check if full PR URL
        pr_match = re.search(r"github\.com/([^/]+)/([^/]+)/pull/(\d+)", url)
        if pr_match:
            return pr_match.group(1), pr_match.group(2), int(pr_match.group(3))

        # Check if repo URL with explicit pr_number
        repo_match = re.search(r"github\.com/([^/]+)/([^/]+?)(?:\.git|/)?$", url)
        if repo_match and pr_number is not None:
            return repo_match.group(1), repo_match.group(2), pr_number

        # Check if shorthand owner/repo
        short_match = re.match(r"^([^/]+)/([^/]+)$", url)
        if short_match and pr_number is not None:
            return short_match.group(1), short_match.group(2), pr_number

        raise ValueError(
            f"Could not parse valid repository owner, name, and PR number from '{url_or_repo}' "
            f"(pr_number={pr_number}). Expected format: https://github.com/owner/repo/pull/123"
        )

    @staticmethod
    def _get_headers() -> Dict[str, str]:
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "AI-Review-Benchmark/1.0",
        }
        if settings.GITHUB_TOKEN:
            headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"
        return headers

    @staticmethod
    async def fetch_pull_request(repo_url: str, pr_number: Optional[int] = None) -> PullRequest:
        owner, repo, number = GitHubService.parse_pr_identifier(repo_url, pr_number)
        base_api = f"https://api.github.com/repos/{owner}/{repo}/pulls/{number}"
        headers = GitHubService._get_headers()

        async with httpx.AsyncClient(timeout=15.0) as client:
            # 1. Fetch PR details
            resp = await client.get(base_api, headers=headers)
            if resp.status_code == 403:
                rate_limit_reset = resp.headers.get("X-RateLimit-Reset", "unknown")
                raise GitHubRateLimitExceeded(
                    f"GitHub API rate limit exceeded. Reset at: {rate_limit_reset}. "
                    "Configure GITHUB_TOKEN in settings or .env to increase limit to 5000 req/hr."
                )
            if resp.status_code == 404:
                raise GitHubAPIError(f"Pull request not found: {owner}/{repo}#{number}")
            if resp.status_code != 200:
                raise GitHubAPIError(f"GitHub API returned status {resp.status_code}: {resp.text}")

            pr_data = resp.json()

            # 2. Fetch diff content
            diff_headers = {**headers, "Accept": "application/vnd.github.v3.diff"}
            diff_resp = await client.get(base_api, headers=diff_headers)
            diff_content = diff_resp.text if diff_resp.status_code == 200 else ""

            # 3. Fetch changed files
            files_resp = await client.get(f"{base_api}/files", headers=headers)
            changed_files: List[ChangedFile] = []
            if files_resp.status_code == 200:
                for f in files_resp.json():
                    changed_files.append(
                        ChangedFile(
                            filename=f.get("filename", ""),
                            status=f.get("status", "modified"),
                            additions=f.get("additions", 0),
                            deletions=f.get("deletions", 0),
                            patch=f.get("patch", ""),
                            new_content=None,
                        )
                    )
            elif diff_content:
                changed_files = DiffParser.parse_unified_diff(diff_content)

            pr_id = f"gh-{owner}-{repo}-{number}"
            return PullRequest(
                id=pr_id,
                repo_url=f"https://github.com/{owner}/{repo}",
                repo_owner=owner,
                repo_name=repo,
                pr_number=number,
                title=pr_data.get("title", f"PR #{number}"),
                description=pr_data.get("body") or "",
                author=pr_data.get("user", {}).get("login", "unknown"),
                base_branch=pr_data.get("base", {}).get("ref", "main"),
                head_branch=pr_data.get("head", {}).get("ref", "feature"),
                diff_content=diff_content,
                changed_files=changed_files,
                ground_truth_findings=[],
            )
