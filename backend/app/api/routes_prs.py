from fastapi import APIRouter, HTTPException
from typing import List
from app.core.database import store
from app.models.schemas import PullRequest, PRFetchRequest
from app.services.github_service import GitHubService, GitHubRateLimitExceeded, GitHubAPIError

router = APIRouter(prefix="/prs", tags=["Pull Requests"])


@router.get("", response_model=List[PullRequest])
def list_pull_requests():
    return store.get_all_prs()


@router.get("/{pr_id}", response_model=PullRequest)
def get_pull_request(pr_id: str):
    pr = store.get_pr(pr_id)
    if not pr:
        raise HTTPException(status_code=404, detail=f"Pull request '{pr_id}' not found")
    return pr


@router.post("/fetch", response_model=PullRequest)
async def fetch_github_pull_request(req: PRFetchRequest):
    try:
        url = req.pr_url or req.repo_url
        pr = await GitHubService.fetch_pull_request(url, req.pr_number)
        store.save_pr(pr)
        return pr
    except GitHubRateLimitExceeded as e:
        raise HTTPException(status_code=429, detail=str(e))
    except (GitHubAPIError, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error fetching PR: {e}")
