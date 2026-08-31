from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.feature_engineering.peer_grouper import PeerGrouper
from app.services.risk_scoring.engine import RiskScoringEngine

router = APIRouter()

@router.post("/pipeline/run")
def trigger_scoring_pipeline(db: Session = Depends(get_db)):
    """
    Triggers the end-to-end peer grouping and anomaly detector scoring pipeline.
    Re-computes peer groups, evaluates all detector signals, and updates risk scores.
    """
    peer_count = PeerGrouper.recompute_peer_groups(db)
    engine = RiskScoringEngine()
    summary = engine.run_pipeline_all_projects(db)
    summary["peer_groups_recomputed"] = peer_count
    return summary
