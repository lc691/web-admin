from fastapi import APIRouter

from .harian import router as harian_router
from .joki import router as joki_router
from .kloter import router as kloter_router

router = APIRouter(
    prefix="/rekap",
    tags=["Portal Joki Admin - Rekap"],
)

router.include_router(harian_router)
router.include_router(joki_router)
router.include_router(kloter_router)
