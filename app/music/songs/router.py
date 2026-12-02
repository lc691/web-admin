"""
Songs Router
============

Main router untuk feature Songs.
"""

from __future__ import annotations

from fastapi import APIRouter

from .page import router as page_router
from .routers.data import (router as data_router)
from .routers.statistics import (router as statistics_router)
from .routers.filters import (router as filters_router)
from .routers.importer import (router as import_router)
from .routers.bulk import (router as bulk_router)
from .routers.export import (router as export_router)
from .routers.daily_rotation import router as daily_rotation_router
from .routers.usage import (router as usage_router)
from .routers.crud import (router as crud_router)

router = APIRouter(
    prefix="/songs",
    tags=["Songs"],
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
    import_router,
)

router.include_router(
    export_router,
)

router.include_router(
    daily_rotation_router,
)

router.include_router(
    usage_router,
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
