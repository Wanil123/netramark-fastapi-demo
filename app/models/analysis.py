from datetime import date

from sqlalchemy import Boolean, Date, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Analysis(TimestampMixin, Base):
    """Represents a sample collection event (blood draw, etc) at a given visit."""
    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(Integer, ForeignKey("patients.id"))
    sample_date: Mapped[date] = mapped_column(Date)
    visit_label: Mapped[str] = mapped_column(String(50))  # "Baseline", "Week-4", etc.
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    patient: Mapped["Patient"] = relationship(back_populates="analyses")  # noqa: F821
    results: Mapped[list["AnalysisResult"]] = relationship(
        back_populates="analysis", cascade="all, delete-orphan",
    )


class AnalysisResult(TimestampMixin, Base):
    """Single biomarker measurement within an analysis."""
    __tablename__ = "analysis_results"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    analysis_id: Mapped[int] = mapped_column(Integer, ForeignKey("analyses.id"))
    biomarker_id: Mapped[int] = mapped_column(Integer, ForeignKey("biomarkers.id"))
    value: Mapped[float] = mapped_column(Float)
    is_abnormal: Mapped[bool] = mapped_column(Boolean, default=False)

    analysis: Mapped["Analysis"] = relationship(back_populates="results")
    biomarker: Mapped["Biomarker"] = relationship(back_populates="analysis_results")  # noqa: F821
