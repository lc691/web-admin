from fastapi import APIRouter

from app.portal_joki.presentation.admin.dashboard import router as dashboard_router
from app.portal_joki.presentation.admin.calendar import router as calendar_router
from app.portal_joki.presentation.admin.holidays import router as holiday_router
from app.portal_joki.presentation.admin.assignments import router as penugasan_router
from app.portal_joki.presentation.admin.master_joki import router as master_joki_router
from app.portal_joki.presentation.admin.master_kloter import router as master_kloter_router
from app.portal_joki.presentation.admin.notes import router as catatan_router
from app.portal_joki.presentation.admin.recaps import router as rekap_router
from app.portal_joki.presentation.admin.reviews import router as review_router
from app.portal_joki.presentation.admin.reports import router as laporan_router
from app.portal_joki.presentation.admin.notifications.routes import router as notifications_router
from app.portal_joki.presentation.admin.settings import router as admin_settings_router


router = APIRouter()


# Dashboard
router.include_router(dashboard_router)

# Kalender dan hari libur
router.include_router(calendar_router)
router.include_router(holiday_router)

# Pengelolaan penugasan
router.include_router(penugasan_router)

# Master Joki
router.include_router(master_joki_router)
router.include_router(master_kloter_router)

# Catatan
router.include_router(catatan_router)
router.include_router(rekap_router)

# Review hasil pekerjaan
router.include_router(review_router)

# Laporan dan statistik
router.include_router(laporan_router)

# Notifikasi Portal Joki Admin
router.include_router(notifications_router)

# Manajemen pengguna dan riwayat aktivitas Admin
router.include_router(admin_settings_router)
