"""
Middleware Configuration untuk SoundON Admin Dashboard.

Menangani:
- Pemeriksaan public route.
- Validasi session authentication.
- Penyimpanan identitas pengguna pada request.state.
- Penanganan unauthorized dan internal authentication error.
- Konfigurasi CORS.
"""

from time import time
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse, RedirectResponse
from starlette.concurrency import run_in_threadpool
from itsdangerous import BadSignature

from app.core.auth import read_session
from app.core.config import settings
from app.core.policy_loader import get_policy
from app.portal_joki.modules.admin_activity.service import AdminActivityService
from app.utils.logger import log


# ============================================================
# MIDDLEWARE REGISTRATION
# ============================================================

def setup_middleware(app: FastAPI) -> FastAPI:
    """
    Mendaftarkan middleware utama aplikasi.

    Args:
        app: Instance FastAPI.

    Returns:
        Instance FastAPI yang telah dikonfigurasi.
    """
    app.middleware("http")(auth_middleware)

    log.info("Authentication middleware registered")
    return app


# ============================================================
# AUTHENTICATION MIDDLEWARE
# ============================================================

async def auth_middleware(request: Request, call_next):
    """
    Middleware autentikasi untuk seluruh request Web dan API.

    Alur:
    1. Periksa apakah endpoint termasuk public route.
    2. Ambil session cookie.
    3. Validasi session.
    4. Simpan identitas pengguna ke request.state.
    5. Teruskan request ke endpoint.

    Unauthorized:
        - API: HTTP 401 JSON.
        - Web: Redirect ke halaman login.

    Internal error:
        - API: HTTP 500 JSON.
        - Web: HTTP 500.
    """
    start_time = time()
    path = request.url.path

    # --------------------------------------------------------
    # 1. PUBLIC ROUTE CHECK
    # --------------------------------------------------------

    policy = get_policy()
    is_public = policy.is_public(path)

    log.debug(
        f"[REQ] method={request.method} "
        f"path={path} public={is_public}"
    )

    if is_public:
        return await call_next(request)

    # --------------------------------------------------------
    # 2. SESSION COOKIE CHECK
    # --------------------------------------------------------

    token = request.cookies.get(settings.AUTH_COOKIE_NAME)

    if not token:
        log.warning(f"[AUTH] Missing session cookie: path={path}")
        return await handle_unauthorized(request, path)

    # --------------------------------------------------------
    # 3. SESSION VALIDATION
    # --------------------------------------------------------

    try:
        user = read_session(token)

        if (
            not isinstance(user, dict)
            or not user.get("username")
            or not user.get("role")
        ):
            raise ValueError("Invalid session payload")

    except BadSignature:
        log.warning(f"[AUTH] Invalid or expired session: path={path}")
        return await handle_unauthorized(request, path)

    except (ValueError, TypeError):
        log.warning(f"[AUTH] Invalid session payload: path={path}")
        return await handle_unauthorized(request, path)

    except Exception:
        log.exception(
            f"[AUTH] Internal session validation error: path={path}"
        )
        return await handle_auth_internal_error(path)

    # --------------------------------------------------------
    # 4. REQUEST USER CONTEXT
    # --------------------------------------------------------

    request.state.user = user
    request.state.user_id = user.get("user_id")
    request.state.username = user.get("username")
    request.state.is_authenticated = True
    request.state.session_token = token

    log.debug(
        f"[AUTH] Authenticated user={user.get('username')} "
        f"role={user.get('role')}"
    )

    # --------------------------------------------------------
    # 5. PROCESS REQUEST
    # --------------------------------------------------------

    response = await call_next(request)

    user = getattr(request.state, "user", None)
    if (
        user
        and user.get("role") == "admin"
        and request.method.upper() in {"POST", "PUT", "PATCH", "DELETE"}
        and path.startswith("/admin/portal-joki/")
        and response.status_code < 400
    ):
        route = request.scope.get("route")
        try:
            await run_in_threadpool(
                AdminActivityService.record_admin_request,
                user=dict(user),
                method=request.method,
                path=path,
                route_name=getattr(route, "name", None),
                route_path=getattr(route, "path", None),
                status_code=response.status_code,
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
            )
        except Exception:
            log.exception("Failed to record Portal Joki admin request activity")

    # --------------------------------------------------------
    # 6. REQUEST LOGGING
    # --------------------------------------------------------

    duration_ms = round((time() - start_time) * 1000, 2)

    log.info(
        f"[REQ DONE] method={request.method} "
        f"path={path} "
        f"status={response.status_code} "
        f"duration={duration_ms}ms"
    )

    return response


# ============================================================
# AUTHENTICATION ERROR HANDLERS
# ============================================================

async def handle_unauthorized(
    request: Request,
    path: str,
):
    """
    Menangani request tanpa session valid.

    API:
        HTTP 401 dengan format JSON standar.

    Web:
        Redirect HTTP 303 menuju halaman login.
    """
    if path.startswith("/api/"):
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "message": "Sesi tidak valid. Silakan login kembali.",
                "code": "UNAUTHORIZED",
            },
            headers={
                "Cache-Control": "no-store",
            },
        )

    return RedirectResponse(
        url="/login",
        status_code=303,
        headers={
            "Cache-Control": "no-cache",
        },
    )


async def handle_auth_internal_error(path: str):
    """
    Menangani kesalahan internal ketika validasi session.

    Kesalahan internal tidak boleh dianggap sebagai
    session tidak valid.
    """
    if path.startswith("/api/"):
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Terjadi kesalahan internal saat memvalidasi sesi.",
                "code": "INTERNAL_ERROR",
            },
            headers={
                "Cache-Control": "no-store",
            },
        )

    return PlainTextResponse(
        content="Terjadi kesalahan internal. Silakan coba kembali.",
        status_code=500,
        headers={
            "Cache-Control": "no-store",
        },
    )


# ============================================================
# REQUEST USER UTILITIES
# ============================================================

def get_current_user(request: Request) -> Optional[dict]:
    """Mengambil data pengguna dari request.state."""
    return getattr(request.state, "user", None)


def get_user_id(request: Request) -> Optional[int]:
    """Mengambil ID pengguna dari request.state."""
    return getattr(request.state, "user_id", None)


def get_username(request: Request) -> Optional[str]:
    """Mengambil username dari request.state."""
    return getattr(request.state, "username", None)


def is_authenticated(request: Request) -> bool:
    """Memeriksa status autentikasi request."""
    return getattr(request.state, "is_authenticated", False)


# ============================================================
# CORS MIDDLEWARE
# ============================================================

def setup_cors_middleware(app: FastAPI) -> FastAPI:
    """
    Mengaktifkan CORS middleware secara opsional.

    Konfigurasi origin diambil dari settings.CORS_ORIGINS.
    """
    from fastapi.middleware.cors import CORSMiddleware

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    log.info("CORS middleware configured")
    return app
