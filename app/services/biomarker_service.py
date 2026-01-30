from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.models.biomarker import Biomarker
from app.schemas.biomarker import BiomarkerCreate, BiomarkerUpdate


async def create_biomarker(db: AsyncSession, data: BiomarkerCreate) -> Biomarker:
    existing = await db.execute(select(Biomarker).where(Biomarker.code == data.code))
    if existing.scalar_one_or_none():
        raise ConflictException(f"Biomarker with code '{data.code}' already exists")

    bm = Biomarker(**data.model_dump())
    db.add(bm)
    await db.flush()
    await db.refresh(bm)
    return bm


async def get_biomarker(db: AsyncSession, biomarker_id: int) -> Biomarker:
    bm = await db.get(Biomarker, biomarker_id)
    if not bm:
        raise NotFoundException(f"Biomarker {biomarker_id} not found")
    return bm


async def list_biomarkers(
    db: AsyncSession, page: int = 1, size: int = 20, category: str | None = None,
) -> tuple[list[Biomarker], int]:
    query = select(Biomarker)
    count_q = select(func.count()).select_from(Biomarker)

    if category:
        query = query.where(Biomarker.category == category)
        count_q = count_q.where(Biomarker.category == category)

    total = (await db.execute(count_q)).scalar() or 0
    offset = (page - 1) * size
    rows = await db.execute(query.offset(offset).limit(size).order_by(Biomarker.id))
    return list(rows.scalars().all()), total


async def update_biomarker(db: AsyncSession, biomarker_id: int, data: BiomarkerUpdate) -> Biomarker:
    bm = await get_biomarker(db, biomarker_id)
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(bm, k, v)
    await db.flush()
    await db.refresh(bm)
    return bm


async def delete_biomarker(db: AsyncSession, biomarker_id: int) -> None:
    bm = await get_biomarker(db, biomarker_id)
    await db.delete(bm)
    await db.flush()
