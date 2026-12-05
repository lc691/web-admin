from fastapi import APIRouter, Depends
from app.dependencies.auth import require_admin
from app.portal_joki.presentation.admin.notes.routes import router as page_router
from app.portal_joki.presentation.admin.notes.create import router as create_router
from app.portal_joki.presentation.admin.notes.update import router as update_router
from app.portal_joki.presentation.admin.notes.delete import router as delete_router
from app.portal_joki.presentation.admin.notes.bulk_actions import router as bulk_router
from app.portal_joki.presentation.admin.notes.export import router as export_router
from app.portal_joki.presentation.admin.notes.api_routes import router as api_router

router = APIRouter(
    prefix="/catatan",
    tags=["Catatan"],
    dependencies=[Depends(require_admin)],
)


router.include_router(page_router)
router.include_router(create_router)
router.include_router(update_router)
router.include_router(delete_router)
router.include_router(bulk_router)
router.include_router(export_router)
router.include_router(api_router)



__all__ = ["router"]
