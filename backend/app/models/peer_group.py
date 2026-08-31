from typing import List, Any
from sqlalchemy import String, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.db.session import Base

class PeerGroup(Base):
    __tablename__ = "peer_groups"

    id: Mapped[str] = mapped_column(String, primary_key=True) # e.g. "Community Hall_Karnataka_5-15L"
    work_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)
    cost_band: Mapped[str] = mapped_column(String, nullable=False) # e.g., "<5L", "5-15L", "15-50L", ">50L"
    member_project_ids: Mapped[Any] = mapped_column(JSON, nullable=False, default=list) # List of project IDs
