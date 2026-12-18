"""Portal Joki admin-account management pages."""

from urllib.parse import urlencode

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from app.core.config import settings
from app.core.csrf import require_csrf_token
from app.core.templates import templates
from app.dependencies.auth import require_admin
from app.portal_joki.modules.admin_users.service import AdminUserService


router = APIRouter(prefix="/pengaturan/pengguna", tags=["Portal Joki Admin"])


def _redirect(message_type: str, message: str) -> RedirectResponse:
    query = urlencode({message_type: message})
    return RedirectResponse(
        f"/admin/portal-joki/pengaturan/pengguna?{query}",
        status_code=303,
    )


def _actor_id(admin: dict) -> int | None:
    if admin.get("auth_source") != "portal_joki_admin_users":
        return None
    try:
        return int(admin.get("user_id")) if admin.get("user_id") is not None else None
    except (TypeError, ValueError):
        return None


@router.get("/", name="portal_joki_admin_users")
async def users_page(request: Request):
    admin = require_admin(request)
    users = AdminUserService.list_all()
    return templates.TemplateResponse(
        "portal_joki/admin/settings/users/index.html",
        {
            "request": request,
            "title": "Manajemen Pengguna",
            "users": users,
            "active_count": sum(1 for user in users if user.get("is_active")),
            "inactive_count": sum(1 for user in users if not user.get("is_active")),
            "current_admin_id": _actor_id(admin),
            "primary_admin_username": settings.ADMIN_USERNAME,
            "success": request.query_params.get("success"),
            "error": request.query_params.get("error"),
        },
    )


@router.post("/create", name="portal_joki_admin_user_create")
async def create_user(
    request: Request,
    csrf_token: str = Form(""),
    full_name: str = Form(...),
    username: str = Form(...),
    password: str = Form(...),
):
    admin = require_admin(request)
    require_csrf_token(request, csrf_token)
    try:
        AdminUserService.create(
            full_name=full_name,
            username=username,
            password=password,
            actor_username=str(admin.get("username") or ""),
        )
    except ValueError as exc:
        return _redirect("error", str(exc))
    return _redirect("success", "Akun Admin berhasil dibuat.")


@router.post("/{user_id}/edit", name="portal_joki_admin_user_edit")
async def edit_user(
    request: Request,
    user_id: int,
    csrf_token: str = Form(""),
    full_name: str = Form(...),
    username: str = Form(...),
):
    admin = require_admin(request)
    require_csrf_token(request, csrf_token)
    try:
        AdminUserService.update_profile(
            user_id,
            full_name=full_name,
            username=username,
        )
    except ValueError as exc:
        return _redirect("error", str(exc))
    return _redirect("success", "Data akun Admin berhasil diperbarui.")


@router.post("/{user_id}/status", name="portal_joki_admin_user_status")
async def update_user_status(
    request: Request,
    user_id: int,
    csrf_token: str = Form(""),
    is_active: str = Form(...),
):
    admin = require_admin(request)
    require_csrf_token(request, csrf_token)
    if is_active not in {"true", "false"}:
        return _redirect("error", "Status akun tidak valid.")
    try:
        AdminUserService.set_active(
            user_id,
            is_active == "true",
            _actor_id(admin),
        )
    except ValueError as exc:
        return _redirect("error", str(exc))
    return _redirect("success", "Status akun berhasil diperbarui.")


@router.post("/{user_id}/password", name="portal_joki_admin_user_password")
async def reset_user_password(
    request: Request,
    user_id: int,
    csrf_token: str = Form(""),
    password: str = Form(...),
):
    require_admin(request)
    require_csrf_token(request, csrf_token)
    try:
        AdminUserService.reset_password(user_id, password)
    except ValueError as exc:
        return _redirect("error", str(exc))
    return _redirect("success", "Password akun berhasil diperbarui.")
