from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.pagination import PaginatedResponse
from app.models.user import User
from app.schemas.analysis import (
    AnalysisCreate, AnalysisRead, AnalysisSummaryRead,
    BiomarkerResultRead, BiomarkerStats,
)
from app.schemas.common import MessageResponse
from app.services import analysis_service

router = APIRouter(prefix="/analyses", tags=["Analyses"])


def _to_read(analysis) -> AnalysisRead:
    """Map ORM analysis + eager-loaded results to our response schema."""
    results = [
        BiomarkerResultRead(
            biomarker_id=r.biomarker_id,
            biomarker_code=r.biomarker.code,
            biomarker_name=r.biomarker.name,
            value=r.value,
            unit=r.biomarker.unit,
            is_abnormal=r.is_abnormal,
        )
        for r in analysis.results
    ]
    return AnalysisRead(
        id=analysis.id, patient_id=analysis.patient_id,
        sample_date=analysis.sample_date, visit_label=analysis.visit_label,
        notes=analysis.notes, created_at=analysis.created_at,
        results=results,
    )


# NOTE: this route must be declared before /{analysis_id} to avoid conflicts
@router.get("/stats/summary", response_model=list[BiomarkerStats])
async def stats_summary(
    biomarker_id: int | None = None,
    treatment_group: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    rows = await analysis_service.get_biomarker_stats(db, biomarker_id, treatment_group)
    return [BiomarkerStats(**row) for row in rows]


@router.get("", response_model=PaginatedResponse[AnalysisSummaryRead])
async def list_analyses(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    patient_id: int | None = None, visit_label: str | None = None,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    analyses, total = await analysis_service.list_analyses(
        db, page=page, size=size, patient_id=patient_id, visit_label=visit_label,
    )
    return PaginatedResponse.create(
        items=[AnalysisSummaryRead.model_validate(a) for a in analyses],
        total=total, page=page, size=size,
    )


@router.post("", response_model=AnalysisRead, status_code=201)
async def create_analysis(data: AnalysisCreate, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    analysis = await analysis_service.create_analysis(db, data)
    return _to_read(analysis)


@router.get("/{analysis_id}", response_model=AnalysisRead)
async def get_analysis(analysis_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    analysis = await analysis_service.get_analysis(db, analysis_id)
    return _to_read(analysis)


@router.delete("/{analysis_id}", response_model=MessageResponse)
async def delete_analysis(analysis_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    await analysis_service.delete_analysis(db, analysis_id)
    return MessageResponse(message="Analysis deleted")
