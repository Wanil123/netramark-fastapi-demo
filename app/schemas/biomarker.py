from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class BiomarkerCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=50, examples=["CRP"])
    name: str = Field(..., min_length=1, max_length=255, examples=["C-Reactive Protein"])
    unit: str = Field(..., min_length=1, max_length=50, examples=["mg/L"])
    lower_bound: float | None = Field(None, ge=0, examples=[0.0])
    upper_bound: float | None = Field(None, ge=0, examples=[10.0])
    category: str = Field(..., min_length=1, max_length=100, examples=["inflammatory"])


class BiomarkerUpdate(BaseModel):
    code: str | None = Field(None, min_length=1, max_length=50)
    name: str | None = Field(None, min_length=1, max_length=255)
    unit: str | None = Field(None, min_length=1, max_length=50)
    lower_bound: float | None = None
    upper_bound: float | None = None
    category: str | None = Field(None, min_length=1, max_length=100)


class BiomarkerRead(BaseModel):
    id: int
    code: str
    name: str
    unit: str
    lower_bound: float | None
    upper_bound: float | None
    category: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
