from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from app.core.database import store
from app.models.schemas import ProoflineFeedbackItem

router = APIRouter(prefix="/proofline", tags=["Proofline Self-Review"])


@router.get("/feedback", response_model=List[ProoflineFeedbackItem])
def get_proofline_feedback():
    return store.get_proofline_feedback()


@router.post("/feedback", response_model=ProoflineFeedbackItem)
def add_proofline_feedback(item: ProoflineFeedbackItem):
    store.add_proofline_feedback(item)
    return item


@router.patch("/feedback/{item_id}", response_model=ProoflineFeedbackItem)
def update_proofline_feedback(item_id: str, updates: Dict[str, Any]):
    updated = store.update_proofline_feedback(item_id, updates)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Proofline feedback item '{item_id}' not found")
    return updated
