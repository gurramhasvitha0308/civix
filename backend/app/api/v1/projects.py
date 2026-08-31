from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.db.session import get_db, engine, Base
from app.models.project import Project
from app.models.risk_score import RiskScore
from app.models.anomaly_signal import AnomalySignal
from app.schemas.project import ProjectOut
from app.schemas.risk import ProjectDetailOut, AnomalySignalOut
from app.services.feature_engineering.peer_grouper import PeerGrouper

router = APIRouter()

def ensure_database_populated(db: Session):
    """Auto-populates database & runs scoring pipeline if database is empty on serverless cold start."""
    Base.metadata.create_all(bind=engine)
    if db.query(Project).count() == 0:
        try:
            from app.services.ingestion.loader import load_seed_data
            from app.services.risk_scoring.engine import RiskScoringEngine
            seed_dir = Path(__file__).parent.parent.parent.parent.parent / "data" / "seed"
            load_seed_data(db, seed_dir)
            PeerGrouper.recompute_peer_groups(db)
            engine_service = RiskScoringEngine()
            engine_service.run_pipeline_all_projects(db)
        except Exception as e:
            print(f"Auto-population error: {e}")

@router.get("", response_model=List[ProjectOut])
def list_projects(
    db: Session = Depends(get_db),
    state: Optional[str] = None,
    work_type: Optional[str] = None,
    risk_tier: Optional[str] = None,
    sort_by_risk: bool = True,
    limit: int = Query(200, ge=1, le=500),
    offset: int = 0
):
    """
    List and filter projects in the CIVIX risk queue.
    Supports filtering by state, work_type, and risk_tier (high|medium|low).
    Auto-populates data if database is empty on serverless cold start.
    """
    ensure_database_populated(db)

    query = db.query(Project)

    if state:
        query = query.filter(Project.state == state)
    if work_type:
        query = query.filter(Project.work_type == work_type)

    projects = query.all()

    # Enrich with latest risk scores
    result = []
    for p in projects:
        latest_risk = db.query(RiskScore).filter(RiskScore.project_id == p.id).order_by(desc(RiskScore.computed_at)).first()
        
        p_dict = ProjectOut.model_validate(p)
        if latest_risk:
            p_dict.latest_risk_score = latest_risk.risk_score
            p_dict.latest_risk_tier = latest_risk.risk_tier
        else:
            p_dict.latest_risk_score = 0.0
            p_dict.latest_risk_tier = "low"

        if risk_tier and p_dict.latest_risk_tier != risk_tier.lower():
            continue

        result.append(p_dict)

    if sort_by_risk:
        result.sort(key=lambda x: x.latest_risk_score or 0.0, reverse=True)

    return result[offset:offset+limit]

@router.get("/{project_id}", response_model=ProjectDetailOut)
def get_project_detail(project_id: str, db: Session = Depends(get_db)):
    """
    Get comprehensive project details including all active anomaly signals,
    risk score breakdown, and peer group baseline statistics.
    """
    ensure_database_populated(db)

    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")

    latest_risk = db.query(RiskScore).filter(RiskScore.project_id == project.id).order_by(desc(RiskScore.computed_at)).first()
    signals = db.query(AnomalySignal).filter(AnomalySignal.project_id == project.id).all()

    peer_projects, level_desc, is_low_conf = PeerGrouper.get_peer_projects_with_fallback(db, project)
    peer_costs = [p.sanctioned_cost for p in peer_projects]

    peer_stats = {
        "sample_size": len(peer_projects),
        "peer_group_level": level_desc,
        "low_confidence": is_low_conf,
        "min_cost": round(min(peer_costs), 2) if peer_costs else 0.0,
        "max_cost": round(max(peer_costs), 2) if peer_costs else 0.0,
        "avg_cost": round(sum(peer_costs)/len(peer_costs), 2) if peer_costs else 0.0
    }

    p_detail = ProjectDetailOut(
        id=project.id,
        mp_name=project.mp_name,
        constituency=project.constituency,
        state=project.state,
        district=project.district,
        work_type=project.work_type,
        description=project.description,
        sanctioned_cost=project.sanctioned_cost,
        sanction_date=project.sanction_date,
        expected_duration_days=project.expected_duration_days,
        implementing_agency=project.implementing_agency,
        latitude=project.latitude,
        longitude=project.longitude,
        status=project.status,
        latest_risk_score=latest_risk.risk_score if latest_risk else 0.0,
        latest_risk_tier=latest_risk.risk_tier if latest_risk else "low",
        signals=[AnomalySignalOut.model_validate(s) for s in signals],
        peer_group_stats=peer_stats
    )

    return p_detail
