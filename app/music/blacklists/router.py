"""
Channel Blacklist Router - Orchestrator

Orchestrator yang mengimport dan menggabungkan semua route.
"""

from fastapi import APIRouter

from .page import router as list_router
from .routes.create import router as create_router
from .routes.delete import router as delete_router


router = APIRouter(
    prefix="/blacklist",
    tags=["Channel Blacklists"],
)

router.include_router(list_router)
router.include_router(create_router)
router.include_router(delete_router)

__all__ = ['router']