from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.pagination import PaginatedResponse
from app.models.user import User
from app.schemas.biomarker import BiomarkerCreate, BiomarkerRead, BiomarkerUpdate
from app.schemas.common import MessageResponse
from app.services import biomarker_service

router = APIRouter(prefix="/biomarkers", tags=["Biomarkers"])


@router.get("", response_model=PaginatedResponse[BiomarkerRead])
async def list_biomarkers(
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    category: str | None = None,
    db: AsyncSession = Depends(get_db),
    _current_user: User = Depends(get_current_user),
):
    biomarkers, total = await biomarker_service.list_biomarkers(db, page=page, size=size, category=category)
    return PaginatedResponse.create(
        items=[BiomarkerRead.model_validate(b) for b in biomarkers],
        total=total, page=page, size=size,
    )


@router.post("", response_model=BiomarkerRead, status_code=201)
async def create_biomarker(data: BiomarkerCreate, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    return await biomarker_service.create_biomarker(db, data)


@router.get("/{biomarker_id}", response_model=BiomarkerRead)
async def get_biomarker(biomarker_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    return await biomarker_service.get_biomarker(db, biomarker_id)


@router.put("/{biomarker_id}", response_model=BiomarkerRead)
async def update_biomarker(biomarker_id: int, data: BiomarkerUpdate, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    return await biomarker_service.update_biomarker(db, biomarker_id, data)


@router.delete("/{biomarker_id}", response_model=MessageResponse)
async def delete_biomarker(biomarker_id: int, db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)):
    await biomarker_service.delete_biomarker(db, biomarker_id)
    return MessageResponse(message="Biomarker deleted")
