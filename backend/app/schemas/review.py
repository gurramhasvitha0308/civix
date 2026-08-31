import datetime
from typing import Optional
from pydantic import BaseModel, Field

class ReviewActionCreate(BaseModel):
    official_id: str = "OFFICIAL-DEMO-01"
    action: str = Field(..., description="verified | escalated | dismissed")
    notes: Optional[str] = None

class ReviewActionOut(BaseModel):
    id: int
    project_id: str
    official_id: str
    action: str
    notes: Optional[str] = None
    action_date: datetime.datetime

    class Config:
        from_attributes = True
