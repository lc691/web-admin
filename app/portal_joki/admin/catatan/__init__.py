from fastapi import APIRouter
from .page import router as page_router
from .create import router as create_router
from .update import router as update_router
from .delete import router as delete_router
from .bulk import router as bulk_router
from .export import router as export_router
from .api import router as api_router

router = APIRouter(prefix="/catatan", tags=["Catatan"])
for child_router in (
    page_router, create_router, update_router, delete_router,
    bulk_router, export_router, api_router,
):
    router.include_router(child_router)

__all__ = ["router"]
