from fastapi import APIRouter

from .dashboard import router as dashboard_router
from .penugasan import router as penugasan_router


router = APIRouter(
    prefix="/joki",
    tags=["Joki"],
)


router.include_router(dashboard_router)
router.include_router(penugasan_router)
