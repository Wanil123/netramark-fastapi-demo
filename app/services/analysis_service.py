from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import NotFoundException
from app.models.analysis import Analysis, AnalysisResult
from app.models.biomarker import Biomarker
from app.models.patient import Patient
from app.schemas.analysis import AnalysisCreate


async def create_analysis(db: AsyncSession, data: AnalysisCreate) -> Analysis:
    # make sure patient exists
    patient = await db.get(Patient, data.patient_id)
    if not patient:
        raise NotFoundException(f"Patient {data.patient_id} not found")

    # fetch all referenced biomarkers in one query
    bm_ids = [r.biomarker_id for r in data.results]
    bm_rows = await db.execute(select(Biomarker).where(Biomarker.id.in_(bm_ids)))
    biomarkers = {b.id: b for b in bm_rows.scalars().all()}

    if len(biomarkers) != len(bm_ids):
        missing = set(bm_ids) - set(biomarkers.keys())
        raise NotFoundException(f"Biomarker(s) not found: {missing}")

    analysis = Analysis(
        patient_id=data.patient_id,
        sample_date=data.sample_date,
        visit_label=data.visit_label,
        notes=data.notes,
    )
    db.add(analysis)
    await db.flush()

    # check each result against normal range and flag abnormals
    for r in data.results:
        bm = biomarkers[r.biomarker_id]
        abnormal = False
        if bm.lower_bound is not None and r.value < bm.lower_bound:
            abnormal = True
        if bm.upper_bound is not None and r.value > bm.upper_bound:
            abnormal = True

        db.add(AnalysisResult(
            analysis_id=analysis.id, biomarker_id=r.biomarker_id,
            value=r.value, is_abnormal=abnormal,
        ))

    await db.flush()
    await db.refresh(analysis)
    return await get_analysis(db, analysis.id)


async def get_analysis(db: AsyncSession, analysis_id: int) -> Analysis:
    result = await db.execute(
        select(Analysis)
        .options(selectinload(Analysis.results).selectinload(AnalysisResult.biomarker))
        .where(Analysis.id == analysis_id)
    )
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise NotFoundException(f"Analysis {analysis_id} not found")
    return analysis


async def list_analyses(
    db: AsyncSession, page: int = 1, size: int = 20,
    patient_id: int | None = None, visit_label: str | None = None,
) -> tuple[list[Analysis], int]:
    query = select(Analysis)
    count_q = select(func.count()).select_from(Analysis)

    if patient_id:
        query = query.where(Analysis.patient_id == patient_id)
        count_q = count_q.where(Analysis.patient_id == patient_id)
    if visit_label:
        query = query.where(Analysis.visit_label == visit_label)
        count_q = count_q.where(Analysis.visit_label == visit_label)

    total = (await db.execute(count_q)).scalar() or 0
    offset = (page - 1) * size
    rows = await db.execute(query.offset(offset).limit(size).order_by(Analysis.id))
    return list(rows.scalars().all()), total


async def delete_analysis(db: AsyncSession, analysis_id: int) -> None:
    analysis = await get_analysis(db, analysis_id)
    await db.delete(analysis)
    await db.flush()


async def get_biomarker_stats(
    db: AsyncSession,
    biomarker_id: int | None = None,
    treatment_group: str | None = None,
) -> list[dict]:
    """
    Compare biomarker values across treatment arms.
    This is basically what you'd want for a quick cohort overview.
    """
    query = (
        select(
            Biomarker.code.label("biomarker_code"),
            Biomarker.name.label("biomarker_name"),
            Patient.treatment_group,
            func.count(AnalysisResult.id).label("sample_count"),
            func.avg(AnalysisResult.value).label("avg_value"),
            func.min(AnalysisResult.value).label("min_value"),
            func.max(AnalysisResult.value).label("max_value"),
        )
        .select_from(AnalysisResult)
        .join(Analysis, AnalysisResult.analysis_id == Analysis.id)
        .join(Patient, Analysis.patient_id == Patient.id)
        .join(Biomarker, AnalysisResult.biomarker_id == Biomarker.id)
        .group_by(Biomarker.code, Biomarker.name, Patient.treatment_group)
    )

    if biomarker_id:
        query = query.where(Biomarker.id == biomarker_id)
    if treatment_group:
        query = query.where(Patient.treatment_group == treatment_group)

    result = await db.execute(query)
    return [dict(row._mapping) for row in result.all()]
