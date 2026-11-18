"""Router modular Master Joki untuk Portal Joki Admin."""

from fastapi import APIRouter

from .page import router as page_router
from .create import router as create_router
from .update import router as update_router
from .password import router as password_router
from .status import router as status_router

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
