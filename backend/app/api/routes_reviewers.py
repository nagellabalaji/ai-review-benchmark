from fastapi import APIRouter, HTTPException
from typing import List
from app.core.database import store
from app.models.schemas import ReviewerConfig

router = APIRouter(prefix="/reviewers", tags=["Reviewers"])


@router.get("", response_model=List[ReviewerConfig])
def list_reviewers():
    return store.get_reviewer_configs()


@router.get("/{reviewer_id}", response_model=ReviewerConfig)
def get_reviewer(reviewer_id: str):
    config = store.get_reviewer_config(reviewer_id)
    if not config:
        raise HTTPException(status_code=404, detail=f"Reviewer '{reviewer_id}' not found")
    return config


@router.post("", response_model=ReviewerConfig)
def save_reviewer_config(config: ReviewerConfig):
    store.save_reviewer_config(config)
    return config
