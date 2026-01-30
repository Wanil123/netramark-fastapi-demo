from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.pagination import PaginatedResponse
from app.models.user import User
from app.schemas.patient import PatientCreate, PatientRead, PatientUpdate
from app.services import patient_service

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("", response_model=PaginatedResponse[PatientRead])
async def list_patients(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    diagnosis: str | None = None,
    treatment_group: str | None = None,
    sex: str | None = None,
    is_active: bool | None = None,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    patients, total = await patient_service.list_patients(
        db, page=page, size=size, diagnosis=diagnosis,
        treatment_group=treatment_group, sex=sex, is_active=is_active,
    )
    items = [PatientRead.model_validate(p) for p in patients]
    return PaginatedResponse.create(items=items, total=total, page=page, size=size)


@router.post("", response_model=PatientRead, status_code=201)
async def create_patient(
    data: PatientCreate, db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    return await patient_service.create_patient(db, data)


@router.get("/{patient_id}", response_model=PatientRead)
async def get_patient(
    patient_id: int, db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    return await patient_service.get_patient(db, patient_id)


@router.patch("/{patient_id}", response_model=PatientRead)
async def update_patient(
    patient_id: int, data: PatientUpdate,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    return await patient_service.update_patient(db, patient_id, data)


@router.delete("/{patient_id}", response_model=PatientRead)
async def delete_patient(
    patient_id: int, db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    """Soft-delete — sets is_active=False."""
    return await patient_service.delete_patient(db, patient_id)
