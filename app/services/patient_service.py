from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import ConflictException, NotFoundException
from app.models.patient import Patient
from app.schemas.patient import PatientCreate, PatientUpdate


async def create_patient(db: AsyncSession, data: PatientCreate) -> Patient:
    existing = await db.execute(
        select(Patient).where(Patient.external_id == data.external_id)
    )
    if existing.scalar_one_or_none():
        raise ConflictException(f"Patient with external_id '{data.external_id}' already exists")

    patient = Patient(**data.model_dump())
    db.add(patient)
    await db.flush()
    await db.refresh(patient)
    return patient


async def get_patient(db: AsyncSession, patient_id: int) -> Patient:
    result = await db.execute(
        select(Patient).options(selectinload(Patient.analyses)).where(Patient.id == patient_id)
    )
    patient = result.scalar_one_or_none()
    if not patient:
        raise NotFoundException(f"Patient {patient_id} not found")
    return patient


async def list_patients(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    diagnosis: str | None = None,
    treatment_group: str | None = None,
    sex: str | None = None,
    is_active: bool | None = None,
) -> tuple[list[Patient], int]:
    query = select(Patient)
    count_q = select(func.count()).select_from(Patient)

    # apply filters — kinda repetitive but it works
    if diagnosis:
        query = query.where(Patient.diagnosis.ilike(f"%{diagnosis}%"))
        count_q = count_q.where(Patient.diagnosis.ilike(f"%{diagnosis}%"))
    if treatment_group:
        query = query.where(Patient.treatment_group == treatment_group)
        count_q = count_q.where(Patient.treatment_group == treatment_group)
    if sex:
        query = query.where(Patient.sex == sex)
        count_q = count_q.where(Patient.sex == sex)
    if is_active is not None:
        query = query.where(Patient.is_active == is_active)
        count_q = count_q.where(Patient.is_active == is_active)

    total = (await db.execute(count_q)).scalar() or 0

    offset = (page - 1) * size
    result = await db.execute(query.offset(offset).limit(size).order_by(Patient.id))
    patients = list(result.scalars().all())

    return patients, total


async def update_patient(db: AsyncSession, patient_id: int, data: PatientUpdate) -> Patient:
    patient = await get_patient(db, patient_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(patient, field, value)
    await db.flush()
    await db.refresh(patient)
    return patient


async def delete_patient(db: AsyncSession, patient_id: int) -> Patient:
    """Soft delete — just marks as inactive."""
    patient = await get_patient(db, patient_id)
    patient.is_active = False
    await db.flush()
    await db.refresh(patient)
    return patient
