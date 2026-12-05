"""Master Kloter router package.

Import `router` from this package in the main application.
"""
from fastapi import APIRouter, Depends
from app.dependencies.auth import require_admin

from app.portal_joki.presentation.admin.master_kloter.routes import router as page_router
from app.portal_joki.presentation.admin.master_kloter.create import router as create_router
from app.portal_joki.presentation.admin.master_kloter.update import router as update_router
from app.portal_joki.presentation.admin.master_kloter.status import router as status_router
from app.portal_joki.presentation.admin.master_kloter.delete import router as delete_router
from app.portal_joki.presentation.admin.master_kloter.bulk_actions import router as bulk_router
from app.portal_joki.presentation.admin.master_kloter.api_routes import router as api_router

router = APIRouter(
    prefix="/kloter",
    tags=["Master Kloter"],
    dependencies=[Depends(require_admin)],
    )

router.include_router(page_router)
router.include_router(create_router)
router.include_router(update_router)
router.include_router(status_router)
router.include_router(delete_router)
router.include_router(bulk_router)
router.include_router(api_router)

__all__ = ["router"]
