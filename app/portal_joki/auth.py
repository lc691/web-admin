"""
Authentication Routes
- Admin Login
- Joki / Member Login
- Logout
- Session Management
- Current User API
"""

from datetime import datetime
from typing import Literal, cast
from pydantic import BaseModel

from fastapi import APIRouter, Form, HTTPException, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse

class AndroidLoginRequest(BaseModel):
    username: str
    password: str
    csrf_token: str
    remember: bool = False

from app.core.auth import (
    create_session,
    verify_password,
    read_session,
)
from app.core.csrf import (
    PRE_SESSION_CSRF_COOKIE_NAME,
    PRE_SESSION_CSRF_MAX_AGE,
    create_preauth_csrf_token,
    require_preauth_csrf_token,
    require_csrf_token,
)
from app.core.config import settings
from app.core.preauth_nonce import PreauthNonceStoreError
from app.core.templates import templates
from app.utils.logger import log

from app.portal_joki.services.auth.login import LoginService


router = APIRouter(
    tags=["authentication"]
)


# ==========================================================
# CONSTANTS
# ==========================================================

SESSION_COOKIE_NAME = settings.AUTH_COOKIE_NAME
SESSION_MAX_AGE = settings.AUTH_COOKIE_MAX_AGE


# ==========================================================
# AUTHENTICATION HELPERS
# ==========================================================

def authenticate_admin(
    username: str,
    password: str,
) -> bool:
    """
    Authenticate Admin menggunakan credential
    yang sudah dikonfigurasi di settings.

    Fungsi ini sengaja dipertahankan agar
    login Admin lama tidak berubah.
    """

    if not username or not password:
        return False

    return (
        username == settings.ADMIN_USERNAME
        and verify_password(
            password,
            settings.ADMIN_PASSWORD_HASH,
        )
    )


def authenticate_joki(
    kode: str,
    password: str,
    ip_address: str | None = None,
):
    """
    Authenticate Joki melalui Portal Joki service.

    Return:
        dict data Joki jika berhasil
        None jika gagal
    """

    if not kode or not password:
        return None

    try:
        result = LoginService.login(
            kode=kode,
            password=password,
            ip_address=ip_address,
        )

        if not result.success:
            log.warning(
                f"[AUTH] Joki login failed: "
                f"kode={kode} | message={result.message}"
            )
            return None

        return result.user

    except Exception as e:
        log.error(
            f"[AUTH] Joki authentication error "
            f"kode={kode}: {e}",
            exc_info=True,
        )
        return None

# ==========================================================
# SESSION COOKIE
# ==========================================================

def set_auth_cookie(
    response: Response,
    token: str,
    remember: bool = False,
):
    """
    Set authentication cookie.
    """

    max_age = (
        60 * 60 * 24 * 7
        if remember
        else None
    )

    response.set_cookie(
        SESSION_COOKIE_NAME,
        token,
        httponly=settings.AUTH_COOKIE_HTTP_ONLY,
        samesite=settings.AUTH_COOKIE_SAMESITE,
        secure=settings.AUTH_COOKIE_SECURE,
        max_age=max_age,
        path="/",
    )


def clear_auth_cookie(
    response: Response,
):
    """
    Clear authentication cookie.
    """

    response.delete_cookie(
        SESSION_COOKIE_NAME,
        path="/",
    )


def set_preauth_csrf_cookie(response: Response, signed_cookie: str) -> None:
    """Set the short-lived, host-only signed cookie for the shared login form."""
    response.set_cookie(
        PRE_SESSION_CSRF_COOKIE_NAME,
        signed_cookie,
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
    """Expire the pre-session cookie after successful authentication."""
    response.set_cookie(
        PRE_SESSION_CSRF_COOKIE_NAME,
        "",
        max_age=0,
        expires=0,
        httponly=True,
        samesite=cast(
            Literal["lax", "strict", "none"],
            settings.AUTH_COOKIE_SAMESITE.lower(),
        ),
        secure=settings.AUTH_COOKIE_SECURE,
        path="/",
    )


def get_session_user(
    token: str,
) -> dict:
    """
    Read user data from session token.
    """

    try:
        return read_session(token)

    except Exception as e:

        log.debug(
            f"[AUTH] Invalid session: {e}"
        )

        return {}


# ==========================================================
# LOGIN PAGE
# ==========================================================

@router.get(
    "/login",
    response_class=HTMLResponse,
)
async def login_page(
    request: Request,
):
    """
    Display login page.

    Jika sudah login, redirect ke halaman
    sesuai role.
    """

    token = request.cookies.get(
        SESSION_COOKIE_NAME
    )

    if token:

        try:

            user = read_session(token)

            if user:

                role = user.get(
                    "role",
                    "admin",
                )

                log.debug(
                    f"[AUTH] User already logged in: "
                    f"{user.get('username')} "
                    f"role={role}"
                )

                # --------------------------------------------------
                # JOKI
                # --------------------------------------------------

                if role == "joki":
                    return RedirectResponse(
                        "/portal-joki/dashboard",
                        status_code=303,
                    )

                # --------------------------------------------------
                # ADMIN
                # --------------------------------------------------

                return RedirectResponse(
                    "/",
                    status_code=303,
                )

        except Exception as e:

            log.debug(
                f"[AUTH] Invalid session on login page: {e}"
            )

    try:
        csrf_token, signed_csrf_cookie = create_preauth_csrf_token()
    except PreauthNonceStoreError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Login is temporarily unavailable. Please try again later.",
        )

    response = templates.TemplateResponse(
        "auth/login.html",
        {
            "request": request,
            "error": request.query_params.get(
                "error"
            ),
            "message": request.query_params.get(
                "message"
            ),
            "next": request.query_params.get(
                "next",
                "/",
            ),
            "csrf_token": csrf_token,
        },
    )
    set_preauth_csrf_cookie(response, signed_csrf_cookie)
    response.headers["Cache-Control"] = "no-store"
    return response


# ==========================================================
# LOGIN ACTION
# ==========================================================

@router.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    csrf_token: str = Form(""),
    remember: bool = Form(False),
):
    """
    Login Admin + Joki.

    Urutan autentikasi:

        1. Admin
        2. Joki

    Admin:
        username = ADMIN_USERNAME

    Joki:
        username = kode Joki
        password = password Joki
    """

    try:
        require_preauth_csrf_token(
            request.cookies.get(PRE_SESSION_CSRF_COOKIE_NAME),
            csrf_token,
        )
    except PreauthNonceStoreError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Login is temporarily unavailable. Please try again later.",
        )

    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    username = username.strip()

    log.info(
        f"[AUTH] Login attempt: "
        f"{username} | IP={client_ip}"
    )

    # ======================================================
    # 1. ADMIN
    # ======================================================

    if authenticate_admin(
        username,
        password,
    ):

        session_data = {
            "user_id": 1,
            "username": username,
            "role": "admin",
            "login_time": datetime.now().isoformat(),
            "ip_address": client_ip,
        }

        token = create_session(
            session_data
        )

        resp = RedirectResponse(
            "/admin/",
            status_code=303,
        )

        set_auth_cookie(
            resp,
            token,
            remember,
        )
        clear_preauth_csrf_cookie(resp)

        log.info(
            f"[AUTH] Admin login success: "
            f"{username} | IP={client_ip} | "
            f"Remember={remember}"
        )

        return resp

    # ======================================================
    # 2. JOKI / MEMBER
    # ======================================================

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
            # Keep both identifiers for existing consumers. The Joki portal
            # services use `id`, while ownership dependencies use `joki_id`.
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

        token = create_session(
            session_data
        )

        # --------------------------------------------------
        # Joki masuk Portal Joki
        # --------------------------------------------------

        resp = RedirectResponse(
            "/portal-joki/dashboard",
            status_code=303,
        )

        set_auth_cookie(
            resp,
            token,
            remember,
        )
        clear_preauth_csrf_cookie(resp)

        log.info(
            f"[AUTH] Joki login success: "
            f"kode={joki_kode} | "
            f"id={joki_id} | "
            f"IP={client_ip} | "
            f"Remember={remember}"
        )

        return resp

    # ======================================================
    # LOGIN FAILED
    # ======================================================

    log.warning(
        f"[AUTH] Login failed: "
        f"{username} | IP={client_ip}"
    )

    # ------------------------------------------------------
    # AJAX REQUEST
    # ------------------------------------------------------

    if (
        request.headers.get(
            "X-Requested-With"
        )
        == "XMLHttpRequest"
    ):

        try:
            fresh_csrf_token, fresh_signed_cookie = create_preauth_csrf_token()
        except PreauthNonceStoreError:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Login is temporarily unavailable. Please try again later.",
            )

        ajax_response = JSONResponse(
            status_code=401,
            content={
                "success": False,
                "detail": "Username/kode atau password salah",
                "csrf_token": fresh_csrf_token,
            },
        )
        set_preauth_csrf_cookie(ajax_response, fresh_signed_cookie)
        return ajax_response

    # ------------------------------------------------------
    # WEB REQUEST
    # ------------------------------------------------------

    return RedirectResponse(
        "/login?error=Invalid credentials",
        status_code=303,
    )


# ==========================================================
# LOGOUT
# ==========================================================

@router.post("/logout")
async def logout(
    request: Request,
    csrf_token: str = Form(""),
):
    """
    Logout Admin maupun Joki.
    """

    # Validasi CSRF berdasarkan session yang sudah diverifikasi middleware.
    require_csrf_token(request, csrf_token)

    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    username = "unknown"
    role = "unknown"

    token = request.cookies.get(
        SESSION_COOKIE_NAME
    )

    if token:

        user = get_session_user(token)

        username = user.get(
            "username",
            "unknown",
        )

        role = user.get(
            "role",
            "unknown",
        )

    log.info(
        f"[AUTH] Logout: "
        f"{username} | role={role} | "
        f"IP={client_ip}"
    )

    resp = RedirectResponse(
        "/login?message=Logged out successfully",
        status_code=303,
    )

    clear_auth_cookie(resp)

    return resp

# ==========================================================
# ANDROID AUTHENTICATION API
# ==========================================================

@router.get("/api/auth/csrf")
async def android_get_csrf(
    response: Response,
):
    """
    Generate CSRF token for Android login.

    Menggunakan mekanisme pre-auth CSRF yang sama
    dengan login website.
    """

    try:
        csrf_token, signed_csrf_cookie = create_preauth_csrf_token()

    except PreauthNonceStoreError:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "success": False,
                "message": "Authentication service temporarily unavailable.",
            },
        )

    set_preauth_csrf_cookie(
        response,
        signed_csrf_cookie,
    )

    response.headers["Cache-Control"] = "no-store"

    return {
        "success": True,
        "csrf_token": csrf_token,
    }


@router.post("/api/auth/login")
async def android_login(
    request: Request,
    payload: AndroidLoginRequest,
):
    """
    Android JSON Login API.

    Mendukung:
        - Admin
        - Joki

    Menggunakan autentikasi dan session website.
    """

    username = payload.username.strip()
    password = payload.password

    if not username or not password:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "message": "Username dan password wajib diisi.",
            },
        )

    # ======================================================
    # CSRF VALIDATION
    # ======================================================

    try:
        require_preauth_csrf_token(
            request.cookies.get(PRE_SESSION_CSRF_COOKIE_NAME),
            payload.csrf_token,
        )

    except PreauthNonceStoreError:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "success": False,
                "message": "Authentication service temporarily unavailable.",
            },
        )

    except HTTPException:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={
                "success": False,
                "message": "CSRF validation failed. Please request a new token.",
            },
        )

    # ======================================================
    # CLIENT INFORMATION
    # ======================================================

    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    log.info(
        f"[ANDROID AUTH] Login attempt: "
        f"{username} | IP={client_ip}"
    )

    # ======================================================
    # 1. ADMIN AUTHENTICATION
    # ======================================================

    if authenticate_admin(username, password):

        session_data = {
            "user_id": 1,
            "username": username,
            "role": "admin",
            "login_time": datetime.now().isoformat(),
            "ip_address": client_ip,
        }

        user_data = {
            "id": 1,
            "username": username,
            "role": "admin",
        }

    else:

        # ==================================================
        # 2. JOKI AUTHENTICATION
        # ==================================================

        joki = authenticate_joki(
            username,
            password,
            ip_address=client_ip,
        )

        if not joki:
            log.warning(
                f"[ANDROID AUTH] Login failed: "
                f"{username} | IP={client_ip}"
            )

            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={
                    "success": False,
                    "message": "Username atau password salah.",
                },
            )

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

    # ======================================================
    # CREATE SESSION
    # ======================================================

    token = create_session(session_data)

    response = JSONResponse(
        content={
            "success": True,
            "message": "Login berhasil.",
            "user": user_data,
        }
    )

    set_auth_cookie(
        response,
        token,
        payload.remember,
    )

    clear_preauth_csrf_cookie(response)

    response.headers["Cache-Control"] = "no-store"

    log.info(
        f"[ANDROID AUTH] Login success: "
        f"{username} | IP={client_ip}"
    )

    return response
# ==========================================================
# CURRENT USER
# ==========================================================

@router.get("/api/auth/me")
async def get_current_user(
    request: Request,
):
    """
    Return current authenticated user.

    Berlaku untuk:
        admin
        joki
    """

    token = request.cookies.get(
        SESSION_COOKIE_NAME
    )

    if not token:

        return JSONResponse(
            status_code=401,
            content={
                "authenticated": False,
                "message": "Not authenticated",
            },
        )

    user = get_session_user(token)

    if not user:

        return JSONResponse(
            status_code=401,
            content={
                "authenticated": False,
                "message": "Invalid session",
            },
        )

    role = user.get(
        "role",
        "admin",
    )

    response_user = {
        "id": user.get("user_id"),
        "username": user.get("username"),
        "role": role,
    }

    # ------------------------------------------------------
    # JOKI DATA
    # ------------------------------------------------------

    if role == "joki":

        response_user.update(
            {
                "joki_id": user.get(
                    "joki_id",
                    user.get("user_id"),
                ),
                "nama": user.get(
                    "nama"
                ),
            }
        )

    return JSONResponse(
        content={
            "authenticated": True,
            "user": response_user,
        }
    )


# ==========================================================
# UNAUTHORIZED
# ==========================================================

@router.get(
    "/unauthorized",
    response_class=HTMLResponse,
)
async def unauthorized_page(
    request: Request,
):
    """
    Display unauthorized access page.
    """

    return templates.TemplateResponse(
        "unauthorized.html",
        {
            "request": request,
            "message": request.query_params.get(
                "message",
                "You don't have permission to access this page.",
            ),
        },
        status_code=403,
    )


# ==========================================================
# SESSION REFRESH
# ==========================================================

@router.post("/api/auth/refresh")
async def refresh_session(
    request: Request,
    response: Response,
):
    """
    Refresh authentication session.

    Role/session data lama dipertahankan.
    """

    # Validate CSRF token
    require_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", ""),
    )

    token = request.cookies.get(
        SESSION_COOKIE_NAME
    )

    if not token:
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "message": "No session",
            },
        )

    try:
        user = read_session(token)

        if not user:
            raise ValueError("Invalid session")

        new_token = create_session(user)

        response.set_cookie(
            SESSION_COOKIE_NAME,
            new_token,
            httponly=settings.AUTH_COOKIE_HTTP_ONLY,
            samesite=settings.AUTH_COOKIE_SAMESITE,
            secure=settings.AUTH_COOKIE_SECURE,
            max_age=SESSION_MAX_AGE,
            path="/",
        )

        return JSONResponse(
            content={
                "success": True,
                "message": "Session refreshed",
            }
        )

    except Exception as e:
        log.error(
            f"[AUTH] Session refresh failed: {e}"
        )

        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "message": "Invalid session",
            },
        )
