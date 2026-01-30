from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class SexEnum(str, Enum):
    male = "M"
    female = "F"
    other = "Other"


class PatientCreate(BaseModel):
    external_id: str = Field(..., min_length=1, max_length=50, examples=["PAT-0042"])
    date_of_birth: date
    sex: SexEnum
    diagnosis: str = Field(..., min_length=1, max_length=255)
    enrollment_date: date
    treatment_group: str | None = Field(None, max_length=100)


class PatientUpdate(BaseModel):
    external_id: str | None = Field(None, min_length=1, max_length=50)
    date_of_birth: date | None = None
    sex: SexEnum | None = None
    diagnosis: str | None = Field(None, min_length=1, max_length=255)
    enrollment_date: date | None = None
    treatment_group: str | None = None
    is_active: bool | None = None


class PatientRead(BaseModel):
    id: int
    external_id: str
    date_of_birth: date
    sex: str
    diagnosis: str
    enrollment_date: date
    treatment_group: str | None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
