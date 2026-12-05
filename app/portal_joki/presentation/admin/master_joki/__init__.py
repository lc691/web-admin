"""Router modular Master Joki untuk Portal Joki Admin."""

from fastapi import APIRouter

from app.portal_joki.presentation.admin.master_joki.routes import router as page_router
from app.portal_joki.presentation.admin.master_joki.create import router as create_router
from app.portal_joki.presentation.admin.master_joki.update import router as update_router
from app.portal_joki.presentation.admin.master_joki.password import router as password_router
from app.portal_joki.presentation.admin.master_joki.status import router as status_router

router = APIRouter(
    prefix="/joki",
    tags=["Portal Joki Admin"],
)

router.include_router(page_router)
router.include_router(create_router)
router.include_router(update_router)
router.include_router(password_router)
router.include_router(status_router)

__all__ = ["router"]
