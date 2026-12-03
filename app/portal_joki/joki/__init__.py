from fastapi import APIRouter
from .auth import router as auth_router
from .dashboard import router as dashboard_router
from .penugasan import router as penugasan_router
from .profile import router as profile_router

router = APIRouter(tags=["Portal Joki"])
router.include_router(auth_router)
router.include_router(dashboard_router)
router.include_router(penugasan_router)
router.include_router(profile_router)
