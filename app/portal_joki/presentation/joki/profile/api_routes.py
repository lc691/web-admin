"""JSON profile endpoints for Joki clients."""

from fastapi import APIRouter, Depends, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.core.csrf import require_csrf_token
from app.dependencies.auth import get_current_joki
from app.portal_joki.services.profile.password_service import PasswordService
from app.portal_joki.services.profile.profile_service import ProfileService


class UpdateProfileRequest(BaseModel):
    nama: str | None = None
    no_hp: str | None = None
    keterangan: str | None = None


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str
    confirm_password: str


router = APIRouter(
    prefix="/api/portal-joki/profile",
    tags=["Android Profile"],
)


@router.get("", name="portal_joki_android_profile")
async def get_profile(user=Depends(get_current_joki)):
    result = ProfileService.get(
        joki_id=int(user["id"]),
        include_sensitive=False,
    )
    return JSONResponse(
        content=jsonable_encoder(result.to_dict()),
        status_code=200 if result.success else 404,
    )


@router.patch("", name="portal_joki_android_profile_update")
async def update_profile(
    request: Request,
    payload: UpdateProfileRequest,
    user=Depends(get_current_joki),
):
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))
    result = ProfileService.update(
        joki_id=int(user["id"]),
        nama=payload.nama,
        no_hp=payload.no_hp,
        keterangan=payload.keterangan,
    )
    return JSONResponse(
        content=jsonable_encoder(result.to_dict()),
        status_code=200 if result.success else 400,
    )


@router.post("/password", name="portal_joki_android_profile_password")
async def change_password(
    request: Request,
    payload: ChangePasswordRequest,
    user=Depends(get_current_joki),
):
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))

    profile_result = ProfileService.get(
        joki_id=int(user["id"]),
        include_sensitive=True,
    )
    if not profile_result.success:
        return JSONResponse(
            content=jsonable_encoder(profile_result.to_dict()),
            status_code=404,
        )

    result = PasswordService.change(
        profile=profile_result.data,
        old_password=payload.old_password,
        new_password=payload.new_password,
        confirm_password=payload.confirm_password,
    )
    return JSONResponse(
        content=jsonable_encoder(result.to_dict()),
        status_code=200 if result.success else 400,
    )
