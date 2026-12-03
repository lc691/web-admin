from fastapi import APIRouter, Depends
from app.dependencies.auth import require_admin

from .harian import router as harian_router
from .joki import router as joki_router
from .kloter import router as kloter_router

router = APIRouter(
    prefix="/rekap",
    tags=["Portal Joki Admin - Rekap"],
    dependencies=[Depends(require_admin)],
)

router.include_router(harian_router)
router.include_router(joki_router)
router.include_router(kloter_router)
