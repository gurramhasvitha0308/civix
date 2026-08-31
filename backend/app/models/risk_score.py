import datetime
from typing import Any
from sqlalchemy import String, Float, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base

class RiskScore(Base):
    __tablename__ = "risk_scores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(String, ForeignKey("projects.id"), nullable=False, index=True)
    risk_score: Mapped[float] = mapped_column(Float, nullable=False) # Normalized 0-1
    risk_tier: Mapped[str] = mapped_column(String, nullable=False, index=True) # low | medium | high
    contributing_signals_json: Mapped[Any] = mapped_column(JSON, nullable=False, default=dict)
    computed_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

    project: Mapped["Project"] = relationship("Project", back_populates="risk_scores")
