"""
Channel Page Router - Orchestrator

Orchestrator yang mengimport dan menggabungkan semua page routers dari folder pages/.
Setiap file di pages/ menangani satu fungsi spesifik.
"""

from fastapi import APIRouter

from .pages.index import router as index_router
from .pages.statistics import router as statistics_router
from .pages.bulk import router as bulk_router
from .pages.compare import router as compare_router
from .pages.export import router as export_router
from .pages.create import router as create_router
from .pages.detail import router as detail_router
from .pages.edit import router as edit_router
from .pages.artists import router as artists_router
from .pages.activity import router as activity_router
from .pages.redirects import router as redirects_router
from .pages.errors import router as errors_router

router = APIRouter(tags=["Channels Pages"])

router.include_router(index_router)
router.include_router(statistics_router)
router.include_router(bulk_router)
router.include_router(compare_router)
router.include_router(export_router)
router.include_router(create_router)
router.include_router(detail_router)
router.include_router(edit_router)
router.include_router(artists_router)
router.include_router(activity_router)
router.include_router(redirects_router)
router.include_router(errors_router)

__all__ = ['router']