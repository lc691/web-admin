"""Central registry for Android-facing Portal Joki APIs."""

from fastapi import APIRouter

from app.portal_joki.presentation.admin.assignments.api import (
    router as admin_assignment_api_router,
)
from app.portal_joki.presentation.android.admin_routes import router as android_admin_router
from app.portal_joki.presentation.authentication.android.routes import (
    router as android_auth_router,
)
from app.portal_joki.presentation.joki.dashboard.routes import (
    android_router as joki_dashboard_api_router,
)
from app.portal_joki.presentation.joki.assignments.queries import (
    android_router as joki_assignment_api_router,
)
from app.portal_joki.presentation.joki.assignments.upload import (
    android_router as joki_upload_api_router,
)
from app.portal_joki.presentation.joki.profile.api_routes import (
    router as joki_profile_api_router,
)
from app.portal_joki.presentation.joki.notifications.routes import (
    router as joki_notifications_api_router,
)


router = APIRouter(tags=["Android API"])

router.include_router(android_auth_router)
router.include_router(android_admin_router)
router.include_router(
    admin_assignment_api_router,
    prefix="/api/portal-joki/admin/penugasan",
)
router.include_router(
    joki_dashboard_api_router,
    prefix="/api/portal-joki/dashboard",
)
router.include_router(
    joki_assignment_api_router,
    prefix="/api/portal-joki/penugasan",
)
router.include_router(
    joki_upload_api_router,
    prefix="/api/portal-joki/penugasan",
)
router.include_router(joki_profile_api_router)
router.include_router(joki_notifications_api_router, prefix="/api/portal-joki")
