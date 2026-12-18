from fastapi import APIRouter

from app.portal_joki.presentation.admin.settings.activity import router as activity_router
from app.portal_joki.presentation.admin.settings.users import router as users_router

router = APIRouter()
router.include_router(users_router)
router.include_router(activity_router)
