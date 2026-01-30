from fastapi import APIRouter

from app.api.v1.analyses import router as analyses_router
from app.api.v1.auth import router as auth_router
from app.api.v1.biomarkers import router as biomarkers_router
from app.api.v1.patients import router as patients_router

api_v1_router = APIRouter()
api_v1_router.include_router(auth_router)
api_v1_router.include_router(patients_router)
api_v1_router.include_router(biomarkers_router)
api_v1_router.include_router(analyses_router)
