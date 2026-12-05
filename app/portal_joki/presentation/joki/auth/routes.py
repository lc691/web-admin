"""Portal Joki URL aliases for the shared authentication system.

Authentication itself is centralized in app.routers.auth. This router only
provides Portal Joki namespace entry/exit URLs and never creates a second
session format.
"""
from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from app.core.csrf import require_csrf_token
from app.portal_joki.auth import clear_auth_cookie

router = APIRouter(tags=["Portal Joki Auth"])


@router.get("/login", name="portal_joki_login")
async def portal_joki_login():
    """Send users to the shared Admin/Joki login page."""
    return RedirectResponse("/login", status_code=303)


@router.post("/logout", name="portal_joki_logout_post")
async def portal_joki_logout_post(
    request: Request,
    csrf_token: str = Form(""),
):
    """Clear the shared signed authentication cookie for a Joki session."""

    require_csrf_token(request, csrf_token)

    response = RedirectResponse(
        "/login?message=Logged out successfully",
        status_code=303,
    )
    clear_auth_cookie(response)
    return response

