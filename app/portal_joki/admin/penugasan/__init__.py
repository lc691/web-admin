"""Router modular untuk administrasi penugasan Portal Joki."""

from fastapi import APIRouter

from .page import router as page_router
from .mutations import router as mutations_router
from .upload_preview import router as upload_preview_router

router = APIRouter(
    prefix="/penugasan",
    tags=["Portal Joki Admin"],
)

router.include_router(page_router)
router.include_router(mutations_router)
router.include_router(upload_preview_router)

__all__ = ["router"]
