from typing import Optional

from fastapi import APIRouter, Request, Form

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.services.auth.password_service import PasswordService
from app.utils.logger import log
from app.portal_joki.presentation.admin.master_joki.helpers import redirect_joki

router = APIRouter()


@router.post(
    "/{joki_id}/reset-password",
    name="portal_joki_admin_joki_reset_password",
)
async def reset_joki_password(
    request: Request,
    joki_id: int,
    new_password: Optional[str] = Form(None),
    csrf_token: str = Form(""),
):
    require_admin(request)
    require_csrf_token(request, csrf_token)

    try:
        result = PasswordService.reset(
            joki_id,
            new_password.strip() if new_password else None,
        )

        if result.get("success"):
            # Password tidak pernah dikirim melalui URL/query string.
            return redirect_joki(success="password_reset")

        return redirect_joki(error="password_reset")

    except Exception as e:
        log.exception(f"Gagal reset password joki {joki_id}: {e}")
        return redirect_joki(error="password_reset")
