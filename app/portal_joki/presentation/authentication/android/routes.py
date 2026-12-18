"""
Android Authentication Routes.

Endpoint autentikasi Android:
- GET  /api/auth/csrf
- POST /api/auth/login
- GET  /api/auth/me
- POST /api/auth/logout
- POST /api/auth/refresh

Menggunakan shared authentication dan session yang sama
dengan Web Portal Joki.
"""

from datetime import datetime

from fastapi import APIRouter, HTTPException, Request, Response
from itsdangerous import BadSignature

from app.core.auth import read_session
from app.core.csrf import (
    CSRF_SESSION_KEY,
    PRE_SESSION_CSRF_COOKIE_NAME,
    create_preauth_csrf_token,
    require_csrf_token,
    require_preauth_csrf_token,
)
from app.core.preauth_nonce import PreauthNonceStoreError

from app.portal_joki.presentation.authentication.android.schemas import (
    AndroidLoginRequest,
)

from app.portal_joki.auth import (
    ALLOWED_ROLES,
    api_error,
    api_success,
    authenticate_admin,
    authenticate_admin_account,
    authenticate_joki,
    build_user_response,
    clear_auth_cookie,
    clear_preauth_csrf_cookie,
    create_user_session,
    get_authenticated_user,
    get_client_ip,
    set_auth_cookie,
    set_preauth_csrf_cookie,
)

from app.portal_joki.modules.admin_activity.service import AdminActivityService
from app.utils.logger import log


router = APIRouter(
    prefix="/api/auth",
    tags=["Android Authentication"],
)


# ============================================================
# CSRF TOKEN
# ============================================================

@router.get("/csrf")
async def android_get_csrf(response: Response):
    """
    Membuat CSRF token untuk Android login.

    Android wajib mempertahankan cookie jar agar signed
    pre-auth cookie ikut terkirim.
    """

    try:
        csrf_token, signed_cookie = create_preauth_csrf_token()

    except PreauthNonceStoreError:
        return api_error(
            message="Authentication service temporarily unavailable.",
            code="AUTH_SERVICE_UNAVAILABLE",
            status_code=503,
        )

    set_preauth_csrf_cookie(
        response,
        signed_cookie,
    )

    response.headers["Cache-Control"] = "no-store"

    return {
        "success": True,
        "csrf_token": csrf_token,
    }


# ============================================================
# LOGIN
# ============================================================

@router.post("/login")
async def android_login(
    request: Request,
    payload: AndroidLoginRequest,
):
    """
    Android JSON login untuk Admin dan Joki.

    Alur:
    1. Validasi input.
    2. Validasi pre-authentication CSRF.
    3. Autentikasi Admin atau Joki.
    4. Membuat shared signed session.
    5. Mengirim authentication cookie.
    """

    username = payload.username.strip()
    password = payload.password

    # --------------------------------------------------------
    # VALIDASI INPUT
    # --------------------------------------------------------

    if not username or not password:
        return api_error(
            message="Username dan password wajib diisi.",
            code="VALIDATION_ERROR",
            status_code=422,
        )

    # --------------------------------------------------------
    # VALIDASI PRE-AUTH CSRF
    # --------------------------------------------------------

    try:
        require_preauth_csrf_token(
            request.cookies.get(PRE_SESSION_CSRF_COOKIE_NAME),
            payload.csrf_token,
        )

    except PreauthNonceStoreError:
        return api_error(
            message="Authentication service temporarily unavailable.",
            code="AUTH_SERVICE_UNAVAILABLE",
            status_code=503,
        )

    except HTTPException:
        return api_error(
            message="CSRF validation failed. Request a new token.",
            code="CSRF_INVALID",
            status_code=403,
        )

    client_ip = get_client_ip(request)

    log.info(
        "[ANDROID AUTH] Login attempt | username=%s | ip=%s",
        username,
        client_ip,
    )

    session_data = None
    user_data = None

    # --------------------------------------------------------
    # ADMIN AUTHENTICATION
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
        user_data = {
            "id": admin_account["user_id"],
            "username": admin_account["username"],
            "role": "admin",
        }

    else:

        # ----------------------------------------------------
        # JOKI AUTHENTICATION
        # ----------------------------------------------------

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

            user_data = {
                "id": joki_id,
                "joki_id": joki_id,
                "username": joki_kode,
                "nama": joki_nama,
                "role": "joki",
            }

    # --------------------------------------------------------
    # LOGIN FAILED
    # --------------------------------------------------------

    if not session_data:

        try:
            fresh_token, fresh_cookie = create_preauth_csrf_token()

        except PreauthNonceStoreError:
            return api_error(
                message="Authentication service temporarily unavailable.",
                code="AUTH_SERVICE_UNAVAILABLE",
                status_code=503,
            )

        response = api_error(
            message="Username atau password salah.",
            code="INVALID_CREDENTIALS",
            status_code=401,
            csrf_token=fresh_token,
        )

        set_preauth_csrf_cookie(
            response,
            fresh_cookie,
        )

        log.warning(
            "[ANDROID AUTH] Login failed | username=%s | ip=%s",
            username,
            client_ip,
        )

        return response

    # --------------------------------------------------------
    # CREATE SHARED SESSION
    # --------------------------------------------------------

    try:
        token = create_user_session(
            session_data,
            payload.remember,
        )

    except Exception:
        log.exception(
            "[ANDROID AUTH] Failed to create session | username=%s",
            username,
        )

        return api_error(
            message="Gagal membuat session. Silakan coba kembali.",
            code="SESSION_CREATION_FAILED",
            status_code=500,
        )

    if admin_account:
        AdminActivityService.record(
            admin_id=(int(admin_account["user_id"]) if admin_account["auth_source"] == "portal_joki_admin_users" else None),
            username=admin_account["username"], action="LOGIN", module="AUTH",
            entity="AdminUser",
            entity_id=(str(admin_account["user_id"]) if admin_account["auth_source"] == "portal_joki_admin_users" else None),
            ip_address=client_ip, user_agent=request.headers.get("user-agent"),
            description="Admin Android login successful",
        )
    response = api_success(
        message="Login berhasil.",
        user=user_data,
    )

    set_auth_cookie(
        response,
        token,
        payload.remember,
    )

    clear_preauth_csrf_cookie(response)

    log.info(
        "[ANDROID AUTH] Login success | username=%s | ip=%s",
        username,
        client_ip,
    )

    return response


# ============================================================
# CURRENT USER
# ============================================================

@router.get("/me")
async def android_current_user(request: Request):
    """
    Mengambil informasi user yang sedang login.

    Menggunakan request.state.user dari authentication
    middleware yang sama dengan Web Portal Joki.
    """

    user = get_authenticated_user(request)

    user_data = build_user_response(user)

    return api_success(
        message="Authenticated.",
        authenticated=True,
        user=user_data,
        csrf_token=user.get(CSRF_SESSION_KEY),
    )


# ============================================================
# LOGOUT
# ============================================================

@router.post("/logout")
async def android_logout(request: Request):
    """
    Logout Android menggunakan shared session.

    CSRF harus valid sebelum cookie dihapus.
    """

    require_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", ""),
    )

    user = get_authenticated_user(request)

    log.info(
        "[ANDROID AUTH] Logout | username=%s | role=%s | ip=%s",
        user.get("username"),
        user.get("role"),
        get_client_ip(request),
    )

    response = api_success(
        message="Logout berhasil.",
    )

    clear_auth_cookie(response)
    clear_preauth_csrf_cookie(response)

    return response


# ============================================================
# SESSION REFRESH
# ============================================================

@router.post("/refresh")
async def refresh_session(request: Request):
    """
    Memperbarui signed session.

    Menggunakan user dan token yang sudah divalidasi
    oleh authentication middleware.

    Session baru dibuat dari data signed session yang
    berhasil dibaca dan diverifikasi.
    """

    # --------------------------------------------------------
    # VALIDASI CSRF
    # --------------------------------------------------------

    require_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", ""),
    )

    # --------------------------------------------------------
    # AMBIL AUTHENTICATED USER
    # --------------------------------------------------------

    user = get_authenticated_user(request)

    token = getattr(
        request.state,
        "session_token",
        None,
    )

    if not token:
        return api_error(
            message="Session not found.",
            code="UNAUTHORIZED",
            status_code=401,
        )

    # --------------------------------------------------------
    # VALIDASI SIGNED SESSION
    # --------------------------------------------------------

    try:
        current_user = read_session(token)

    except BadSignature:
        return api_error(
            message="Session is invalid or expired.",
            code="UNAUTHORIZED",
            status_code=401,
        )

    if (
        not current_user
        or current_user.get("role") not in ALLOWED_ROLES
    ):
        return api_error(
            message="Invalid session.",
            code="UNAUTHORIZED",
            status_code=401,
        )

    # --------------------------------------------------------
    # PASTIKAN SESSION SESUAI DENGAN USER MIDDLEWARE
    # --------------------------------------------------------

    if (
        current_user.get("role") != user.get("role")
        or current_user.get("username") != user.get("username")
    ):
        return api_error(
            message="Session identity mismatch.",
            code="UNAUTHORIZED",
            status_code=401,
        )

    # --------------------------------------------------------
    # CREATE NEW SESSION
    # --------------------------------------------------------

    remember = bool(
        current_user.get("remember", False)
    )

    try:
        new_token = create_user_session(
            current_user,
            remember=remember,
        )

    except Exception:
        log.exception(
            "[ANDROID AUTH] Failed to refresh session | username=%s",
            current_user.get("username"),
        )

        return api_error(
            message="Gagal memperbarui session.",
            code="SESSION_REFRESH_FAILED",
            status_code=500,
        )

    # --------------------------------------------------------
    # RESPONSE
    # --------------------------------------------------------

    response = api_success(
        message="Session refreshed.",
        user=build_user_response(current_user),
        csrf_token=current_user.get(CSRF_SESSION_KEY),
    )

    set_auth_cookie(
        response,
        new_token,
        remember=remember,
    )

    log.info(
        "[ANDROID AUTH] Session refreshed | username=%s",
        current_user.get("username"),
    )

    return response
