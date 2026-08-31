import datetime
from sqlalchemy import String, Float, Integer, Date, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base

class ProgressReport(Base):
    __tablename__ = "progress_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(String, ForeignKey("projects.id"), nullable=False, index=True)
    report_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    percent_complete: Mapped[float] = mapped_column(Float, nullable=False)
    remarks: Mapped[str] = mapped_column(Text, nullable=True)
    photo_url: Mapped[str] = mapped_column(String, nullable=True)

    project: Mapped["Project"] = relationship("Project", back_populates="progress_reports")
