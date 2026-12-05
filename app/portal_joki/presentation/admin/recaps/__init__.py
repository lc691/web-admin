from fastapi import APIRouter, Depends
from app.dependencies.auth import require_admin

from app.portal_joki.presentation.admin.recaps.daily import router as harian_router
from app.portal_joki.presentation.admin.recaps.by_joki import router as joki_router
from app.portal_joki.presentation.admin.recaps.by_kloter import router as kloter_router

router = APIRouter(
    prefix="/rekap",
    tags=["Portal Joki Admin - Rekap"],
    dependencies=[Depends(require_admin)],
)

router.include_router(harian_router)
router.include_router(joki_router)
router.include_router(kloter_router)
