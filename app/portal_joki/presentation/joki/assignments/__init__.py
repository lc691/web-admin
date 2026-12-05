"""Joki assignment routes."""
from fastapi import APIRouter
from app.portal_joki.presentation.joki.assignments.routes import router as pages_router
from app.portal_joki.presentation.joki.assignments.queries import router as data_router
from app.portal_joki.presentation.joki.assignments.create import router as create_router
from app.portal_joki.presentation.joki.assignments.upload import router as upload_router


router = APIRouter(
    prefix="/penugasan",
    tags=["Portal Joki Penugasan"]
    )

router.include_router(create_router)
router.include_router(data_router)
router.include_router(upload_router)
router.include_router(pages_router)


__all__ = ["router"]
