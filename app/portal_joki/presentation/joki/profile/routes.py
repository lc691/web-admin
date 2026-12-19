from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from app.dependencies.auth import get_current_joki
from app.portal_joki.services.profile.profile_service import ProfileService
from app.portal_joki.services.profile.password_service import PasswordService
from app.core.templates import templates
from app.core.csrf import require_csrf_token

router = APIRouter(tags=["Portal Joki Profile"])


def _profile_page(request, user, profile, message=None, error=None, status_code=200):
    return templates.TemplateResponse(
        "portal_joki/joki/profile/index.html",
        {
            "request": request,
            "title": "Profil Saya",
            "active_page": "profile",
            "user": user,
            "csrf_token": user.get("_csrf_token", ""),
            "profile": profile or {},
            "message": message,
            "error": error,
        },
        status_code=status_code,
    )


@router.get("/profile", name="portal_joki_profile")
async def profile_page(request: Request, user=Depends(get_current_joki)):
    result = ProfileService.get(joki_id=int(user["id"]), include_sensitive=False)
    if not result.success:
        return _profile_page(request, user, {}, error=result.message, status_code=404)
    return _profile_page(request, user, result.data)


@router.post("/profile", name="portal_joki_profile_update")
async def profile_update(
    request: Request,
    nama: str = Form(...),
    no_hp: str = Form(""),
    keterangan: str = Form(""),
    csrf_token: str = Form(""),
    user=Depends(get_current_joki),
):
    require_csrf_token(request, csrf_token)
    result = ProfileService.update(
        joki_id=int(user["id"]),
        nama=nama,
        no_hp=no_hp,
        keterangan=keterangan,
    )
    refreshed = ProfileService.get(joki_id=int(user["id"]), include_sensitive=False)
    profile = refreshed.data if refreshed.success else {"nama": nama, "no_hp": no_hp, "keterangan": keterangan}
    if result.success:
        return _profile_page(request, user, profile, message=result.message)
    return _profile_page(request, user, profile, error=result.message, status_code=400)


@router.post("/profile/password", name="portal_joki_profile_password")
async def profile_change_password(
    request: Request,
    old_password: str = Form(...),
    new_password: str = Form(...),
    confirm_password: str = Form(...),
    csrf_token: str = Form(""),
    user=Depends(get_current_joki),
):
    require_csrf_token(request, csrf_token)
    profile_result = ProfileService.get(joki_id=int(user["id"]), include_sensitive=True)
    if not profile_result.success:
        return _profile_page(request, user, {}, error=profile_result.message, status_code=404)
    result = PasswordService.change(
        profile=profile_result.data,
        old_password=old_password,
        new_password=new_password,
        confirm_password=confirm_password,
    )
    safe_result = ProfileService.get(joki_id=int(user["id"]), include_sensitive=False)
    profile = safe_result.data if safe_result.success else {}
    if result.success:
        return _profile_page(request, user, profile, message=result.message)
    return _profile_page(request, user, profile, error=result.message, status_code=400)
