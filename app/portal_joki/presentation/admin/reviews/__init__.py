"""Admin Review router package.

The public router preserves the existing /review URL prefix and endpoint names.
"""

from fastapi import APIRouter

from app.portal_joki.presentation.admin.reviews.routes import router as pages_router
from app.portal_joki.presentation.admin.reviews.commands import router as mutations_router
from app.portal_joki.presentation.admin.reviews.queries import router as queries_router

router = APIRouter(
    prefix="/review",
    tags=["Portal Joki Admin"],
)

router.include_router(queries_router)
router.include_router(mutations_router)
router.include_router(pages_router)

__all__ = ["router"]
