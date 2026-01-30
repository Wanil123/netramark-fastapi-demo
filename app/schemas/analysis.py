from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AnalysisResultCreate(BaseModel):
    biomarker_id: int
    value: float = Field(..., gt=0)


class AnalysisCreate(BaseModel):
    patient_id: int
    sample_date: date
    visit_label: str = Field(..., pattern=r"^(Baseline|Week-\d+)$", examples=["Baseline", "Week-4"])
    notes: str | None = None
    results: list[AnalysisResultCreate] = Field(..., min_length=1)

    @field_validator("results")
    @classmethod
    def no_duplicate_biomarkers(cls, v):
        ids = [r.biomarker_id for r in v]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate biomarker_id in results")
        return v


class BiomarkerResultRead(BaseModel):
    biomarker_id: int
    biomarker_code: str
    biomarker_name: str
    value: float
    unit: str
    is_abnormal: bool


class AnalysisRead(BaseModel):
    id: int
    patient_id: int
    sample_date: date
    visit_label: str
    notes: str | None
    created_at: datetime
    results: list[BiomarkerResultRead]

    model_config = ConfigDict(from_attributes=True)


class AnalysisSummaryRead(BaseModel):
    """Lighter version without nested results, used for list endpoints."""
    id: int
    patient_id: int
    sample_date: date
    visit_label: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BiomarkerStats(BaseModel):
    biomarker_code: str
    biomarker_name: str
    treatment_group: str | None
    sample_count: int
    avg_value: float
    min_value: float
    max_value: float
