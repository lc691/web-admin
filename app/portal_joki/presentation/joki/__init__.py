from fastapi import APIRouter
from app.portal_joki.presentation.joki.auth.routes import router as auth_router
from app.portal_joki.presentation.joki.dashboard.routes import router as dashboard_router
from app.portal_joki.presentation.joki.assignments import router as penugasan_router
from app.portal_joki.presentation.joki.profile.routes import router as profile_router
from app.portal_joki.presentation.joki.notifications.routes import router as notifications_router
from app.portal_joki.presentation.joki.history import router as history_router

router = APIRouter(tags=["Portal Joki"])
router.include_router(auth_router)
router.include_router(dashboard_router)
router.include_router(penugasan_router)
router.include_router(profile_router)
router.include_router(notifications_router)
router.include_router(history_router)
