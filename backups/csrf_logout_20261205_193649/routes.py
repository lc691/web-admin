"""Portal Joki URL aliases for the shared authentication system.

Authentication itself is centralized in app.routers.auth. This router only
provides Portal Joki namespace entry/exit URLs and never creates a second
session format.
"""
from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse

from app.portal_joki.auth import clear_auth_cookie

router = APIRouter(tags=["Portal Joki Auth"])


@router.get("/login", name="portal_joki_login")
async def portal_joki_login():
    """Send users to the shared Admin/Joki login page."""
    return RedirectResponse("/login", status_code=303)


@router.post("/logout", name="portal_joki_logout_post")
async def portal_joki_logout_post(request: Request):
    """Clear the shared signed authentication cookie for a Joki session."""
    response = RedirectResponse(
        "/login?message=Logged out successfully",
        status_code=303,
    )
    clear_auth_cookie(response)
    return response


@router.get("/logout", name="portal_joki_logout")
async def portal_joki_logout_get(request: Request):
    """Compatibility endpoint for old bookmarks; POST is preferred."""
    response = RedirectResponse(
        "/login?message=Logged out successfully",
        status_code=303,
    )
    clear_auth_cookie(response)
    return response
