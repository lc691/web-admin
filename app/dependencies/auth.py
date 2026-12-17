from fastapi import Depends, HTTPException, Request, status
from app.portal_joki.repositories.auth.auth_repository import AuthRepository


# ==========================================================
# CURRENT USER
# ==========================================================

def get_current_user(request: Request) -> dict:
    """
    Mengambil user yang sudah diautentikasi oleh middleware.
    """

    user = getattr(request.state, "user", None)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Silakan login terlebih dahulu.",
        )

    return user


# ==========================================================
# ADMIN
# ==========================================================

def require_admin(
    request: Request,
) -> dict:
    """
    Hanya Admin yang boleh mengakses endpoint ini.

    Mendukung pemanggilan langsung:
        require_admin(request)

    maupun FastAPI dependency:
        Depends(require_admin)
    """

    user = getattr(request.state, "user", None)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Silakan login terlebih dahulu.",
        )

    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses hanya untuk Admin.",
        )

    return user


# ==========================================================
# JOKI
# ==========================================================

def get_current_joki(
    user: dict = Depends(get_current_user),
) -> dict:
    """
    Hanya Joki yang boleh mengakses endpoint Portal Joki.
    """

    if user.get("role") != "joki":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses hanya untuk Joki.",
        )

    # Normalize the Joki identifier across old and new signed sessions.
    # Older cookies may contain `joki_id`/`user_id` without the `id` alias.
    normalized = dict(user)
    raw_joki_id = (
        normalized.get("joki_id")
        or normalized.get("id")
        or normalized.get("user_id")
    )

    try:
        joki_id = int(raw_joki_id)
        if joki_id <= 0:
            raise ValueError
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session Joki tidak memiliki identitas yang valid.",
        )

    # Database errors intentionally propagate.
    # Do not interpret infrastructure failures as inactive accounts.
    if not AuthRepository.is_active(joki_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun Joki tidak aktif atau tidak ditemukan.",
        )

    normalized["id"] = joki_id
    normalized["joki_id"] = joki_id

    return normalized


def get_current_joki_id(
    user: dict = Depends(get_current_joki),
) -> int:
    return user["joki_id"]


def get_current_joki_name(
    user: dict = Depends(get_current_joki),
) -> str:
    return user["nama"]


def get_current_joki_code(
    user: dict = Depends(get_current_joki),
) -> str:
    return user["kode"]


def get_current_joki_session(
    user: dict = Depends(get_current_joki),
) -> dict:
    return user


# ==========================================================
# OPTIONAL JOKI
# ==========================================================

def get_optional_joki(
    request: Request,
):
    """
    Mengembalikan session Joki jika ada.
    Tidak melempar error jika belum login.
    """

    user = getattr(request.state, "user", None)

    if not user:
        return None

    if user.get("role") != "joki":
        return None

    return user
