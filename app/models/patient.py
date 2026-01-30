from datetime import date

from sqlalchemy import Boolean, Date, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Patient(TimestampMixin, Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    external_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)  # e.g. "PAT-0042"
    date_of_birth: Mapped[date] = mapped_column(Date)
    sex: Mapped[str] = mapped_column(String(10))  # M / F / Other
    diagnosis: Mapped[str] = mapped_column(String(255))
    enrollment_date: Mapped[date] = mapped_column(Date)
    treatment_group: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # lazy="selectin" would be nicer but we handle it explicitly in service layer
    analyses: Mapped[list["Analysis"]] = relationship(  # noqa: F821
        back_populates="patient",
        cascade="all, delete-orphan",
    )
