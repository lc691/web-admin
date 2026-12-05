"""Modular routes for Portal Joki admin holiday management."""

from fastapi import APIRouter

from app.portal_joki.presentation.admin.holidays.routes import router as page_router
from app.portal_joki.presentation.admin.holidays.commands import router as mutations_router
from app.portal_joki.presentation.admin.holidays.queries import router as queries_router

router = APIRouter(
    prefix="/holiday",
    tags=["Portal Joki Admin"]
)

router.include_router(page_router)
router.include_router(mutations_router)
router.include_router(queries_router)
