from fastapi import APIRouter, Request

from app.dependencies.auth import require_admin
from app.portal_joki.repositories.auth.auth_repo import AuthRepository
from app.utils.logger import log
from .helpers import redirect_joki

router = APIRouter()


@router.post(
    "/{joki_id}/deactivate",
    name="portal_joki_admin_joki_deactivate",
)
async def deactivate_joki(request: Request, joki_id: int):
    require_admin(request)

    try:
        success = AuthRepository.delete(
            joki_id,
            hard_delete=False,
        )
        if success:
            return redirect_joki(success="deactivated")
        return redirect_joki(error="deactivate_failed")

    except Exception as e:
        log.exception(f"Gagal menonaktifkan joki {joki_id}: {e}")
        return redirect_joki(error="deactivate_failed")


@router.post(
    "/{joki_id}/restore",
    name="portal_joki_admin_joki_restore",
)
async def restore_joki(request: Request, joki_id: int):
    require_admin(request)

    try:
        success = AuthRepository.restore(joki_id)
        if success:
            return redirect_joki(success="restored")
        return redirect_joki(error="restore_failed")

    except Exception as e:
        log.exception(f"Gagal mengaktifkan kembali joki {joki_id}: {e}")
        return redirect_joki(error="restore_failed")
