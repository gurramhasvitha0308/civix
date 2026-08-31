import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from app.schemas.anomaly import AnomalySignalOut

class RiskScoreOut(BaseModel):
    id: int
    project_id: str
    risk_score: float = Field(..., ge=0.0, le=1.0)
    risk_tier: str
    contributing_signals_json: Dict[str, Any]
    computed_at: datetime.datetime

    class Config:
        from_attributes = True

class ProjectDetailOut(BaseModel):
    id: str
    mp_name: str
    constituency: str
    state: str
    district: str
    work_type: str
    description: str
    sanctioned_cost: float
    sanction_date: datetime.date
    expected_duration_days: int
    implementing_agency: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    status: str
    latest_risk_score: Optional[float] = None
    latest_risk_tier: Optional[str] = None
    signals: List[AnomalySignalOut] = []
    peer_group_stats: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True
