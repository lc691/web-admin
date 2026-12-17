from fastapi import APIRouter, Form, Request

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.modules.master_joki.service import (
    MasterJokiError,
    MasterJokiService,
)
from app.utils.logger import log
from app.portal_joki.presentation.admin.master_joki.helpers import redirect_joki


router = APIRouter()


@router.post(
    "/{joki_id}/deactivate",
    name="portal_joki_admin_joki_deactivate",
)
async def deactivate_joki(
    request: Request,
    joki_id: int,
    csrf_token: str = Form(""),
):
    require_admin(request)
    require_csrf_token(request, csrf_token)

    try:
        MasterJokiService.set_status(joki_id, False)
        return redirect_joki(success="deactivated")
    except MasterJokiError:
        return redirect_joki(error="deactivate_failed")
    except Exception as exc:
        log.exception("Gagal menonaktifkan joki %s: %s", joki_id, exc)
        return redirect_joki(error="deactivate_failed")


@router.post(
    "/{joki_id}/restore",
    name="portal_joki_admin_joki_restore",
)
async def restore_joki(
    request: Request,
    joki_id: int,
    csrf_token: str = Form(""),
):
    require_admin(request)
    require_csrf_token(request, csrf_token)

    try:
        MasterJokiService.set_status(joki_id, True)
        return redirect_joki(success="restored")
    except MasterJokiError:
        return redirect_joki(error="restore_failed")
    except Exception as exc:
        log.exception("Gagal mengaktifkan kembali joki %s: %s", joki_id, exc)
        return redirect_joki(error="restore_failed")
