"""Joki assignment routes."""
from fastapi import APIRouter
from .pages import router as pages_router
from .data import router as data_router
from .create import router as create_router
from .upload import router as upload_router


router = APIRouter(
    prefix="/penugasan",
    tags=["Portal Joki Penugasan"]
    )

router.include_router(create_router)
router.include_router(data_router)
router.include_router(upload_router)
router.include_router(pages_router)


__all__ = ["router"]
