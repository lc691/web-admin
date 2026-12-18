"""Joki assignment routes."""

from fastapi import APIRouter

from app.portal_joki.presentation.joki.assignments.routes import (
    router as pages_router,
)
from app.portal_joki.presentation.joki.assignments.queries import (
    router as data_router,
)
from app.portal_joki.presentation.joki.assignments.upload import (
    router as upload_router,
)


router = APIRouter(
    prefix="/penugasan",
    tags=["Portal Joki Penugasan"],
)

# Route statis /data harus didaftarkan sebelum /{penugasan_id}.
router.include_router(data_router)

# Daftar dan detail penugasan.
router.include_router(pages_router)

# Upload hasil pekerjaan.
router.include_router(upload_router)


__all__ = ["router"]
