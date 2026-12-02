from fastapi import APIRouter

from .dashboard import router as dashboard_router
from .calendar import router as calendar_router
from .holiday import router as holiday_router
from .penugasan import router as penugasan_router
from .master_joki import router as master_joki_router
from .master_kloter import router as master_kloter_router
from .catatan import router as catatan_router
from .rekap import router as rekap_router
from .review import router as review_router
from .laporan import router as laporan_router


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
