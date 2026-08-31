import datetime
from sqlalchemy import String, Float, Integer, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base

class Expenditure(Base):
    __tablename__ = "expenditure"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(String, ForeignKey("projects.id"), nullable=False, index=True)
    date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    payment_mode: Mapped[str] = mapped_column(String, nullable=False) # e.g. Direct Benefit Transfer, Bank Transfer, Cheque
    vendor_name: Mapped[str] = mapped_column(String, nullable=False)

    project: Mapped["Project"] = relationship("Project", back_populates="expenditures")
