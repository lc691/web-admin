"""
Portal Joki Authentication Routes.

Features:
- Admin authentication.
- Joki authentication.
- Web login and logout.
- Android JSON authentication API.
- CSRF protection.
- Session management.
- Current user information.
- Session refresh.
"""

from datetime import datetime
from typing import Literal, cast

from fastapi import (
    APIRouter,
    Form,
    HTTPException,
    Request,
    Response,
    status,
)

from fastapi.responses import (
    HTMLResponse,
    JSONResponse,
    RedirectResponse,
)

from pydantic import BaseModel

from app.core.auth import (
    DEFAULT_SESSION_MAX_AGE,
    REMEMBER_SESSION_MAX_AGE,
    create_session,
    read_session,
    verify_password,
)

from app.core.config import settings

from app.core.csrf import (
    CSRF_SESSION_KEY,
    PRE_SESSION_CSRF_COOKIE_NAME,
    PRE_SESSION_CSRF_MAX_AGE,
    create_preauth_csrf_token,
    require_csrf_token,
    require_preauth_csrf_token,
)

from app.core.preauth_nonce import PreauthNonceStoreError

from app.core.templates import templates

from app.portal_joki.services.auth.login_service import LoginService
from app.portal_joki.modules.admin_users.service import AdminUserService
from app.portal_joki.modules.admin_activity.service import AdminActivityService

from app.utils.logger import log

from itsdangerous import BadSignature


# ============================================================
# ROUTER
# ============================================================

router = APIRouter(tags=["authentication"])


# ============================================================
# CONSTANTS
# ============================================================

SESSION_COOKIE_NAME = settings.AUTH_COOKIE_NAME

# Kompatibilitas dengan kode lama.
SESSION_MAX_AGE = DEFAULT_SESSION_MAX_AGE

# Remember Me maksimal 7 hari.
REMEMBER_ME_MAX_AGE = REMEMBER_SESSION_MAX_AGE

ALLOWED_ROLES = {"admin", "joki"}


# ============================================================
# REQUEST SCHEMAS
# ============================================================


# ============================================================
# RESPONSE HELPERS
# ============================================================

def api_error(
    message: str,
    code: str,
    status_code: int,
    **extra,
) -> JSONResponse:
    """Membuat respons error API dengan format konsisten."""

    content = {
        "success": False,
        "message": message,
        "code": code,
    }

    content.update(extra)

    return JSONResponse(
        status_code=status_code,
        content=content,
        headers={
            "Cache-Control": "no-store",
        },
    )


def api_success(
    message: str,
    **data,
) -> JSONResponse:
    """Membuat respons sukses API."""

    content = {
        "success": True,
        "message": message,
    }

    content.update(data)

    return JSONResponse(
        content=content,
        headers={
            "Cache-Control": "no-store",
        },
    )


def get_client_ip(request: Request) -> str:
    """Mengambil alamat IP client."""

    if request.client:
        return request.client.host

    return "unknown"


def get_authenticated_user(request: Request) -> dict:
    """
    Mengambil user yang sudah divalidasi middleware.

    Tidak membaca ulang cookie karena middleware
    sudah melakukan validasi session.
    """

    user = getattr(request.state, "user", None)

    if not isinstance(user, dict):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )

    return user


def build_user_response(user: dict) -> dict:
    """Membentuk data user yang aman untuk dikirim ke client."""

    role = user.get("role")

    if role not in ALLOWED_ROLES:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user role.",
        )

    if role == "admin":
        return {
            "id": user.get("user_id"),
            "username": user.get("username"),
            "role": "admin",
        }

    joki_id = user.get(
        "joki_id",
        user.get("id", user.get("user_id")),
    )

    return {
        "id": joki_id,
        "joki_id": joki_id,
        "username": user.get("username"),
        "nama": user.get("nama"),
        "role": "joki",
    }


# ============================================================
# AUTHENTICATION
# ============================================================

def authenticate_admin_account(
    username: str,
    password: str,
) -> dict | None:
    """Authenticate the configured primary admin or a database admin."""
    if not username or not password:
        return None

    if (
        username == settings.ADMIN_USERNAME
        and verify_password(password, settings.ADMIN_PASSWORD_HASH)
    ):
        return {
            "user_id": 1,
            "username": settings.ADMIN_USERNAME,
            "full_name": "Admin Utama",
            "auth_source": "environment",
        }

    return AdminUserService.authenticate(username, password)


def authenticate_admin(
    username: str,
    password: str,
) -> bool:
    """Backward-compatible boolean admin authentication helper."""
    return authenticate_admin_account(username, password) is not None


def authenticate_joki(
    kode: str,
    password: str,
    ip_address: str | None = None,
) -> dict | None:
    """
    Memvalidasi credential Joki.

    Gangguan database dan kesalahan internal
    sengaja tidak ditelan sebagai login gagal.
    """

    if not kode or not password:
        return None

    result = LoginService.login(
        kode=kode,
        password=password,
        ip_address=ip_address,
    )

    if not result.success:
        log.warning(
            "[AUTH] Joki login rejected | kode=%s | reason=%s",
            kode,
            result.message,
        )

        return None

    return result.user


# ============================================================
# SESSION MANAGEMENT
# ============================================================

def set_auth_cookie(
    response: Response,
    token: str,
    remember: bool = False,
) -> None:
    """
    Memasang authentication session cookie.

    Session normal:
        Cookie session browser tanpa persistent max_age.

    Remember Me:
        Cookie disimpan maksimal 7 hari.
    """

    max_age = (
        REMEMBER_ME_MAX_AGE
        if remember
        else None
    )

    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        max_age=max_age,
        httponly=settings.AUTH_COOKIE_HTTP_ONLY,
        samesite=settings.AUTH_COOKIE_SAMESITE,
        secure=settings.AUTH_COOKIE_SECURE,
        path="/",
    )


def clear_auth_cookie(response: Response) -> None:
    """Menghapus authentication session cookie."""

    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
    )


def set_preauth_csrf_cookie(
    response: Response,
    signed_cookie: str,
) -> None:
    """Memasang cookie CSRF sementara sebelum login."""

    response.set_cookie(
        key=PRE_SESSION_CSRF_COOKIE_NAME,
        value=signed_cookie,
        max_age=PRE_SESSION_CSRF_MAX_AGE,
        httponly=True,
        samesite=cast(
            Literal["lax", "strict", "none"],
            settings.AUTH_COOKIE_SAMESITE.lower(),
        ),
        secure=settings.AUTH_COOKIE_SECURE,
        path="/",
    )


def clear_preauth_csrf_cookie(response: Response) -> None:
    """Menghapus cookie CSRF sementara."""

    response.delete_cookie(
        key=PRE_SESSION_CSRF_COOKIE_NAME,
        path="/",
    )


def get_session_user(token: str) -> dict:
    """Membaca data user dari signed session."""

    try:
        return read_session(token)

    except BadSignature:
        log.debug(
            "[AUTH] Invalid or expired session"
        )

        return {}


def create_user_session(
    user_data: dict,
    remember: bool = False,
) -> str:
    """
    Membuat signed session untuk Web dan Android.

    Masa berlaku signed session harus sama dengan
    masa berlaku cookie persistent.

    Session normal:
        Mengikuti DEFAULT_SESSION_MAX_AGE.

    Remember Me:
        Menggunakan REMEMBER_ME_MAX_AGE.

    CSRF token yang sudah ada pada user_data
    tetap dipertahankan oleh create_session().
    """

    remember = bool(remember)

    session_data = {
        **user_data,
        "remember": remember,
    }

    expires_in = (
        REMEMBER_ME_MAX_AGE
        if remember
        else SESSION_MAX_AGE
    )

    return create_session(
        session_data,
        expires_in=expires_in,
    )


# ============================================================
# LOGIN PAGE
# ============================================================

@router.get(
    "/login",
    response_class=HTMLResponse,
)
async def login_page(request: Request):
    """Menampilkan halaman login."""

    token = request.cookies.get(SESSION_COOKIE_NAME)

    if token:
        try:
            user = read_session(token)
            role = user.get("role")

            if role == "joki":
                return RedirectResponse(
                    "/portal-joki/dashboard",
                    status_code=303,
                )

            if role == "admin":
                return RedirectResponse(
                    "/",
                    status_code=303,
                )

        except BadSignature:
            log.debug(
                "[AUTH] Expired session on login page"
            )

    try:
        csrf_token, signed_cookie = create_preauth_csrf_token()

    except PreauthNonceStoreError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Login is temporarily unavailable.",
        )

    response = templates.TemplateResponse(
        "auth/login.html",
        {
            "request": request,
            "error": request.query_params.get("error"),
            "message": request.query_params.get("message"),
            "next": request.query_params.get("next", "/"),
            "csrf_token": csrf_token,
        },
    )

    set_preauth_csrf_cookie(
        response,
        signed_cookie,
    )

    response.headers["Cache-Control"] = "no-store"

    return response


# ============================================================
# WEB LOGIN
# ============================================================

@router.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    csrf_token: str = Form(""),
    remember: bool = Form(False),
):
    """
    Login Admin dan Joki melalui Web.

    Urutan:
    1. Validasi CSRF.
    2. Autentikasi Admin.
    3. Autentikasi Joki.
    4. Buat session.
    """

    try:
        require_preauth_csrf_token(
            request.cookies.get(PRE_SESSION_CSRF_COOKIE_NAME),
            csrf_token,
        )

    except PreauthNonceStoreError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Login is temporarily unavailable.",
        )

    client_ip = get_client_ip(request)

    username = username.strip()

    log.info(
        "[AUTH] Login attempt | username=%s | ip=%s",
        username,
        client_ip,
    )

    # --------------------------------------------------------
    # ADMIN LOGIN
    # --------------------------------------------------------

    admin_account = authenticate_admin_account(username, password)
    if admin_account:
        session_data = {
            "user_id": admin_account["user_id"],
            "username": admin_account["username"],
            "full_name": admin_account.get("full_name"),
            "role": "admin",
            "auth_source": admin_account["auth_source"],
            "login_time": datetime.now().isoformat(),
            "ip_address": client_ip,
        }

        token = create_user_session(
            session_data,
            remember,
        )

        response = RedirectResponse(
            "/admin/",
            status_code=303,
        )

        set_auth_cookie(
            response,
            token,
            remember,
        )

        AdminActivityService.record(
            admin_id=(int(admin_account["user_id"]) if admin_account["auth_source"] == "portal_joki_admin_users" else None),
            username=admin_account["username"], action="LOGIN", module="AUTH",
            entity="AdminUser",
            entity_id=(str(admin_account["user_id"]) if admin_account["auth_source"] == "portal_joki_admin_users" else None),
            ip_address=client_ip, user_agent=request.headers.get("user-agent"),
            description="Admin web login successful",
        )

        clear_preauth_csrf_cookie(response)

        log.info(
            "[AUTH] Admin login success | username=%s | ip=%s",
            username,
            client_ip,
        )

        return response

    # --------------------------------------------------------
    # JOKI LOGIN
    # --------------------------------------------------------

    joki = authenticate_joki(
        username,
        password,
        ip_address=client_ip,
    )

    if joki:
        joki_id = joki.get("id")
        joki_kode = joki.get("kode")
        joki_nama = joki.get("nama")

        session_data = {
            "id": joki_id,
            "user_id": joki_id,
            "joki_id": joki_id,
            "username": joki_kode,
            "kode": joki_kode,
            "nama": joki_nama,
            "role": "joki",
            "login_time": datetime.now().isoformat(),
            "ip_address": client_ip,
        }

        token = create_user_session(
            session_data,
            remember,
        )

        response = RedirectResponse(
            "/portal-joki/dashboard",
            status_code=303,
        )

        set_auth_cookie(
            response,
            token,
            remember,
        )

        clear_preauth_csrf_cookie(response)

        log.info(
            "[AUTH] Joki login success | id=%s | ip=%s",
            joki_id,
            client_ip,
        )

        return response

    # --------------------------------------------------------
    # LOGIN FAILED
    # --------------------------------------------------------

    log.warning(
        "[AUTH] Login failed | username=%s | ip=%s",
        username,
        client_ip,
    )

    is_ajax = (
        request.headers.get("X-Requested-With")
        == "XMLHttpRequest"
    )

    if is_ajax:
        try:
            fresh_token, fresh_cookie = create_preauth_csrf_token()

        except PreauthNonceStoreError:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Login is temporarily unavailable.",
            )

        response = JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                "success": False,
                "message": "Username/kode atau password salah.",
                "code": "INVALID_CREDENTIALS",
                "csrf_token": fresh_token,
            },
        )

        set_preauth_csrf_cookie(
            response,
            fresh_cookie,
        )

        return response

    return RedirectResponse(
        "/login?error=Invalid credentials",
        status_code=303,
    )


# ============================================================
# WEB LOGOUT
# ============================================================

@router.post("/logout")
async def logout(
    request: Request,
    csrf_token: str = Form(""),
):
    """Logout Admin maupun Joki melalui Web."""

    require_csrf_token(
        request,
        csrf_token,
    )

    user = get_authenticated_user(request)

    log.info(
        "[AUTH] Logout | username=%s | role=%s | ip=%s",
        user.get("username"),
        user.get("role"),
        get_client_ip(request),
    )

    response = RedirectResponse(
        "/login?message=Logged out successfully",
        status_code=303,
    )

    clear_auth_cookie(response)
    clear_preauth_csrf_cookie(response)

    return response


# ============================================================
# UNAUTHORIZED PAGE
# ============================================================

@router.get(
    "/unauthorized",
    response_class=HTMLResponse,
)
async def unauthorized_page(request: Request):
    """Menampilkan halaman unauthorized."""

    return templates.TemplateResponse(
        "unauthorized.html",
        {
            "request": request,
            "message": request.query_params.get(
                "message",
                "You don't have permission to access this page.",
            ),
        },
        status_code=status.HTTP_403_FORBIDDEN,
    )


# ============================================================
