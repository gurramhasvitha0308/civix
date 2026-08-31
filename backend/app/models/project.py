import datetime
from sqlalchemy import String, Float, Integer, Date, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base

class Project(Base):
    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String, primary_key=True, index=True)
    mp_name: Mapped[str] = mapped_column(String, nullable=False, index=True)
    constituency: Mapped[str] = mapped_column(String, nullable=False, index=True)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)
    district: Mapped[str] = mapped_column(String, nullable=False, index=True)
    work_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    sanctioned_cost: Mapped[float] = mapped_column(Float, nullable=False) # In INR / Lakhs
    sanction_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    expected_duration_days: Mapped[int] = mapped_column(Integer, nullable=False)
    implementing_agency: Mapped[str] = mapped_column(String, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=True)
    longitude: Mapped[float] = mapped_column(Float, nullable=True)
    status: Mapped[str] = mapped_column(String, default="ongoing", index=True) # ongoing, completed, delayed, stalled

    expenditures: Mapped[list["Expenditure"]] = relationship("Expenditure", back_populates="project", cascade="all, delete-orphan")
    progress_reports: Mapped[list["ProgressReport"]] = relationship("ProgressReport", back_populates="project", cascade="all, delete-orphan")
    anomaly_signals: Mapped[list["AnomalySignal"]] = relationship("AnomalySignal", back_populates="project", cascade="all, delete-orphan")
    risk_scores: Mapped[list["RiskScore"]] = relationship("RiskScore", back_populates="project", cascade="all, delete-orphan")
    review_actions: Mapped[list["ReviewAction"]] = relationship("ReviewAction", back_populates="project", cascade="all, delete-orphan")
