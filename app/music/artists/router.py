"""
Artists Router
==============

Main router untuk feature Artists.
"""

from __future__ import annotations

from fastapi import APIRouter

from .page import router as page_router
from .routers.data import router as data_router
from .routers.statistics import router as statistics_router
from .routers.filters import router as filters_router
from .routers.bulk import router as bulk_router
from .routers.crud import router as crud_router


router = APIRouter(
    prefix="/artists",
    tags=["Artists"],
)

# ==========================================================
# PAGE
# ==========================================================

router.include_router(
    page_router,
)

# ==========================================================
# API
# ==========================================================

router.include_router(
    data_router,
)

router.include_router(
    statistics_router,
)

router.include_router(
    filters_router,
)

router.include_router(
    bulk_router,
)

# ==========================================================
# CRUD (HARUS PALING BAWAH)
# ==========================================================

router.include_router(
    crud_router,
)

__all__ = [
    "router",
]
