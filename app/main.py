"""
SoundON Admin Dashboard - Aplikasi Utama
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.exceptions import RequestValidationError

from app.core.config import settings
from app.core.middleware import setup_middleware
from app.core.routes import register_routers, setup_static_files
from app.core.exceptions import (
    validation_exception_handler,
    business_exception_handler,
    general_exception_handler,
    BusinessError,
)
from app.utils.logger import log


# ============================================================
# DIRECTORY CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATES_DIR = BASE_DIR / "templates"
ASSETS_DIR = TEMPLATES_DIR / "assets"
# ============================================================
# LIFESPAN
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Menangani event startup dan shutdown aplikasi."""

    log.info(f"🚀 Menjalankan {settings.APP_NAME} v{settings.APP_VERSION}")
    log.info(f"Mode debug: {settings.DEBUG}")
    log.info(f"Environment: {settings.ENVIRONMENT}")
    log.info(f"Cookie autentikasi: {settings.AUTH_COOKIE_NAME}")

    # Test database connection
    try:
        from app.core.database import test_connection

        if test_connection():
            log.info("✅ Database connected successfully")
        else:
            log.warning("⚠️ Database connection failed")

    except ImportError:
        log.warning("⚠️ Database module not found")

    except Exception as e:
        log.error(f"❌ Database error: {e}")

    yield

    log.info(f"🛑 Mematikan {settings.APP_NAME}")


# ============================================================
# ASSET CONFIGURATION
# ============================================================

def setup_assets(app: FastAPI):
    """Memasang direktori aset dari templates/assets."""

    if not ASSETS_DIR.is_dir():
        log.warning(f"⚠️ Direktori assets tidak ditemukan: {ASSETS_DIR}")
        return
    app.mount(
        "/assets",
        StaticFiles(directory=str(ASSETS_DIR)),
        name="assets",
    )

    log.info(f"📦 Assets directory: {ASSETS_DIR}")
    log.info("🌐 Assets URL: /assets/")


# ============================================================
# APPLICATION FACTORY
# ============================================================

def create_app() -> FastAPI:
    """Membuat dan mengkonfigurasi aplikasi FastAPI."""

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
        lifespan=lifespan,
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        openapi_url="/openapi.json" if settings.DEBUG else None,
    )

    # Exception handlers
    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )

    app.add_exception_handler(
        BusinessError,
        business_exception_handler,
    )

    app.add_exception_handler(
        Exception,
        general_exception_handler,
    )

    # Middleware
    setup_middleware(app)

    # Assets
    setup_assets(app)
    setup_static_files(app)

    # Application routers
    register_routers(app)

    return app


# ============================================================
# APPLICATION INSTANCE
# ============================================================

app = create_app()


# ============================================================
# DEVELOPMENT SERVER
# ============================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info",
    )
