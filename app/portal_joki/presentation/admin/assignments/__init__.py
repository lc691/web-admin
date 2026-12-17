"""Router modular untuk administrasi penugasan Portal Joki."""

from fastapi import APIRouter

from app.portal_joki.presentation.admin.assignments.routes import router as page_router
from app.portal_joki.presentation.admin.assignments.commands import router as mutations_router
from app.portal_joki.presentation.admin.assignments.upload_preview import router as upload_preview_router
from app.portal_joki.presentation.admin.assignments.api import router as api_router

router = APIRouter(
    prefix="/penugasan",
    tags=["Portal Joki Admin"],
)

router.include_router(page_router)
router.include_router(mutations_router)
router.include_router(upload_preview_router)
router.include_router(api_router, prefix="/api")

__all__ = ["router"]
