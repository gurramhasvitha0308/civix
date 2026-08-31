import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.api.deps import get_current_official
from app.models.project import Project
from app.models.review_action import ReviewAction
from app.schemas.review import ReviewActionCreate, ReviewActionOut

router = APIRouter()

@router.post("/projects/{project_id}/review", response_model=ReviewActionOut)
def record_review_action(
    project_id: str,
    payload: ReviewActionCreate,
    db: Session = Depends(get_db),
    official: dict = Depends(get_current_official)
):
    """
    Submits an official's human-in-the-loop review decision (verified | escalated | dismissed)
    with audit notes. Updates project status accordingly.
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")

    action = payload.action.lower()
    if action not in ["verified", "escalated", "dismissed"]:
        raise HTTPException(status_code=400, detail="Action must be 'verified', 'escalated', or 'dismissed'")

    review = ReviewAction(
        project_id=project.id,
        official_id=official.get("official_id", payload.official_id),
        action=action,
        notes=payload.notes,
        action_date=datetime.datetime.utcnow()
    )
    db.add(review)

    # Decision-Support status transition: Only human action changes reviewed status
    if action == "verified":
        project.status = "verified_clean"
    elif action == "escalated":
        project.status = "escalated_investigation"
    elif action == "dismissed":
        project.status = "alert_dismissed"

    db.commit()
    db.refresh(review)
    return review

@router.get("/projects/{project_id}/reviews", response_model=List[ReviewActionOut])
def get_review_history(project_id: str, db: Session = Depends(get_db)):
    """
    Returns audit trail history of official review actions for a given project.
    """
    reviews = db.query(ReviewAction).filter(ReviewAction.project_id == project_id).order_by(ReviewAction.action_date.desc()).all()
    return reviews
