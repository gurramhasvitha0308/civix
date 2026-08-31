import datetime
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

class AnomalySignalOut(BaseModel):
    id: int
    project_id: str
    signal_type: str
    score: float = Field(..., ge=0.0, le=1.0)
    evidence_json: Dict[str, Any]
    computed_at: datetime.datetime

    class Config:
        from_attributes = True
