"""Modular routes for Portal Joki admin holiday management."""

from fastapi import APIRouter

from .page import router as page_router
from .mutations import router as mutations_router
from .queries import router as queries_router

router = APIRouter(
    prefix="/holiday",
    tags=["Portal Joki Admin"]
)

router.include_router(page_router)
router.include_router(mutations_router)
router.include_router(queries_router)
