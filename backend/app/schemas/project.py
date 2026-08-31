import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

class ProjectBase(BaseModel):
    mp_name: str
    constituency: str
    state: str
    district: str
    work_type: str
    description: str
    sanctioned_cost: float = Field(..., gt=0, description="Cost in Lakhs INR")
    sanction_date: datetime.date
    expected_duration_days: int = Field(..., gt=0)
    implementing_agency: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    status: str = "ongoing"

class ProjectCreate(ProjectBase):
    id: str

class ProjectOut(ProjectBase):
    id: str
    latest_risk_score: Optional[float] = None
    latest_risk_tier: Optional[str] = None

    class Config:
        from_attributes = True

class ExpenditureOut(BaseModel):
    id: int
    project_id: str
    date: datetime.date
    amount: float
    payment_mode: str
    vendor_name: str

    class Config:
        from_attributes = True

class ProgressReportOut(BaseModel):
    id: int
    project_id: str
    report_date: datetime.date
    percent_complete: float
    remarks: Optional[str] = None
    photo_url: Optional[str] = None

    class Config:
        from_attributes = True
