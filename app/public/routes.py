"""
Public Website Routes - DCSTV
=============================

Route untuk website publik DCSTV.

Tidak menggunakan authentication middleware admin.
Business logic ditangani oleh service layer.
"""

from typing import Optional, List
from fastapi import APIRouter, Request, Query, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse

from app.public.services.homepage_service import HomepageService
from app.public.services.show_service import ShowService
from app.public.services.vip_service import VIPService
from app.public.exceptions import ShowNotFoundError, DatabaseError
from app.core.templates import templates
from app.utils.logger import log


router = APIRouter(
    tags=["public"],
)

# Initialize services
homepage_service = HomepageService()
show_service = ShowService()
vip_service = VIPService()


# ==========================================================
# HOME
# ==========================================================

@router.get(
    "/",
    response_class=HTMLResponse,
)
async def home(request: Request):
    """
    Homepage DCSTV.
    """
    try:
        data = homepage_service.get_homepage_data(
            trending_limit=10,
            latest_limit=15,
            popular_limit=10,
        )

        return templates.TemplateResponse(
            "public/home.html",
            {
                "request": request,
                **data,
            },
        )
    except DatabaseError as e:
        log.error(f"Homepage database error: {e}", exc_info=True)
        # Return fallback page with error message
        return templates.TemplateResponse(
            "public/home.html",
            {
                "request": request,
                "trending": [],
                "latest_shows": [],
                "popular_shows": [],
                "vip_packages": [],
                "stats": {
                    "trending_count": 0,
                    "latest_count": 0,
                    "popular_count": 0,
                    "vip_package_count": 0,
                },
                "error_message": "Maaf, terjadi masalah saat memuat data. Silakan coba lagi nanti.",
            },
        )


# ==========================================================
# SHOW DETAIL
# ==========================================================

@router.get(
    "/drama/{show_id}",
    response_class=HTMLResponse,
)
async def show_detail(
    request: Request,
    show_id: int,
):
    """
    Halaman detail drama beserta daftar episode.
    """
    try:
        data = show_service.get_show_detail(show_id)

        if not data:
            return templates.TemplateResponse(
                "public/404.html",
                {
                    "request": request,
                    "message": "Drama tidak ditemukan.",
                },
                status_code=404,
            )

        return templates.TemplateResponse(
            "public/show_detail.html",
            {
                "request": request,
                **data,
            },
        )

    except ShowNotFoundError:
        return templates.TemplateResponse(
            "public/404.html",
            {
                "request": request,
                "message": "Drama tidak ditemukan.",
            },
            status_code=404,
        )
    except DatabaseError as e:
        log.error(f"Show detail error: {e}", exc_info=True)
        return templates.TemplateResponse(
            "public/error.html",
            {
                "request": request,
                "message": "Terjadi kesalahan saat memuat detail drama.",
            },
            status_code=500,
        )


# ==========================================================
# SEARCH
# ==========================================================

@router.get(
    "/search",
    response_class=HTMLResponse,
)
async def search_page(
    request: Request,
    q: str = Query(..., min_length=1, max_length=100),
):
    """
    Halaman hasil pencarian drama.
    """
    try:
        results = show_service.search_shows(q, limit=20)

        return templates.TemplateResponse(
            "public/search.html",
            {
                "request": request,
                "query": q,
                "results": results,
                "total": len(results),
            },
        )

    except DatabaseError as e:
        log.error(f"Search error: {e}", exc_info=True)
        return templates.TemplateResponse(
            "public/search.html",
            {
                "request": request,
                "query": q,
                "results": [],
                "total": 0,
                "error_message": "Terjadi kesalahan saat mencari data.",
            },
            status_code=500,
        )


# ==========================================================
# VIP PACKAGES
# ==========================================================

@router.get(
    "/vip",
    response_class=HTMLResponse,
)
async def vip_page(request: Request):
    """
    Halaman paket VIP.
    """
    try:
        packages = vip_service.get_vip_packages()

        return templates.TemplateResponse(
            "public/vip.html",
            {
                "request": request,
                "vip_packages": packages,
            },
        )

    except DatabaseError as e:
        log.error(f"VIP page error: {e}", exc_info=True)
        return templates.TemplateResponse(
            "public/vip.html",
            {
                "request": request,
                "vip_packages": [],
                "error_message": "Maaf, terjadi masalah saat memuat paket VIP.",
            },
            status_code=500,
        )


# ==========================================================
# API ROUTES
# ==========================================================

@router.get(
    "/api/home",
    response_class=JSONResponse,
)
async def home_api():
    """
    API sederhana untuk mengambil data homepage.

    Berguna jika nanti sebagian homepage menggunakan
    AJAX / fetch tanpa reload halaman.
    """
    try:
        data = homepage_service.get_homepage_data(
            trending_limit=10,
            latest_limit=12,
            popular_limit=10,
        )

        return JSONResponse(
            {
                "success": True,
                "data": data,
            }
        )

    except DatabaseError as e:
        log.error(f"API home error: {e}", exc_info=True)
        return JSONResponse(
            {
                "success": False,
                "message": "Terjadi kesalahan saat memuat data.",
            },
            status_code=500,
        )


@router.get(
    "/api/drama/{show_id}",
    response_class=JSONResponse,
)
async def show_detail_api(show_id: int):
    """
    API detail drama.
    """
    try:
        data = show_service.get_show_detail(show_id)

        if not data:
            return JSONResponse(
                {
                    "success": False,
                    "message": "Drama tidak ditemukan.",
                },
                status_code=404,
            )

        return JSONResponse(
            {
                "success": True,
                "data": data,
            }
        )

    except ShowNotFoundError:
        return JSONResponse(
            {
                "success": False,
                "message": "Drama tidak ditemukan.",
            },
            status_code=404,
        )
    except DatabaseError as e:
        log.error(f"API show detail error: {e}", exc_info=True)
        return JSONResponse(
            {
                "success": False,
                "message": "Terjadi kesalahan saat memuat data.",
            },
            status_code=500,
        )


@router.get(
    "/api/vip",
    response_class=JSONResponse,
)
async def vip_api():
    """
    API paket VIP.
    """
    try:
        packages = vip_service.get_vip_packages()

        return JSONResponse(
            {
                "success": True,
                "data": packages,
            }
        )

    except DatabaseError as e:
        log.error(f"API VIP error: {e}", exc_info=True)
        return JSONResponse(
            {
                "success": False,
                "message": "Terjadi kesalahan saat memuat paket VIP.",
            },
            status_code=500,
        )


@router.get(
    "/api/search",
    response_class=JSONResponse,
)
async def search_api(
    q: str = Query(..., min_length=1, max_length=100),
    limit: int = Query(20, ge=1, le=100),
):
    """
    API pencarian drama.
    """
    try:
        results = show_service.search_shows(q, limit=limit)

        return JSONResponse(
            {
                "success": True,
                "data": {
                    "query": q,
                    "results": results,
                    "total": len(results),
                    "limit": limit,
                },
            }
        )

    except DatabaseError as e:
        log.error(f"API search error: {e}", exc_info=True)
        return JSONResponse(
            {
                "success": False,
                "message": "Terjadi kesalahan saat mencari data.",
            },
            status_code=500,
        )


@router.get(
    "/api/popular",
    response_class=JSONResponse,
)
async def popular_api(
    limit: int = Query(10, ge=1, le=50),
):
    """
    API drama populer.
    """
    try:
        shows = show_service.get_popular_shows(limit=limit)

        return JSONResponse(
            {
                "success": True,
                "data": {
                    "shows": shows,
                    "total": len(shows),
                    "limit": limit,
                },
            }
        )

    except DatabaseError as e:
        log.error(f"API popular error: {e}", exc_info=True)
        return JSONResponse(
            {
                "success": False,
                "message": "Terjadi kesalahan saat memuat data.",
            },
            status_code=500,
        )


# ==========================================================
# ERROR HANDLER / FALLBACK
# ==========================================================

@router.get(
    "/404",
    response_class=HTMLResponse,
)
async def not_found_page(request: Request):
    """
    Halaman 404 public.
    """
    return templates.TemplateResponse(
        "public/404.html",
        {
            "request": request,
            "message": "Halaman tidak ditemukan.",
        },
        status_code=404,
    )


@router.get(
    "/500",
    response_class=HTMLResponse,
)
async def server_error_page(request: Request):
    """
    Halaman 500 public.
    """
    return templates.TemplateResponse(
        "public/error.html",
        {
            "request": request,
            "message": "Terjadi kesalahan pada server. Silakan coba lagi nanti.",
        },
        status_code=500,
    )


# ==========================================================
# HEALTH CHECK
# ==========================================================

@router.get(
    "/health",
    response_class=JSONResponse,
)
async def health_check():
    """
    Health check endpoint untuk monitoring.
    """
    return JSONResponse(
        {
            "status": "healthy",
            "service": "public-website",
        }
    )


# ==========================================================
# ABOUT PAGE
# ==========================================================

@router.get(
    "/about",
    response_class=HTMLResponse,
)
async def about_page(request: Request):
    """
    Halaman tentang DracinShort.
    """
    # Optional: Data team
    team = [
        {
            "name": "John Doe",
            "role": "Founder & CEO",
            "social": {
                "twitter": "https://twitter.com/johndoe",
                "linkedin": "https://linkedin.com/in/johndoe"
            }
        },
        {
            "name": "Jane Smith",
            "role": "CTO",
            "social": {
                "github": "https://github.com/janesmith",
                "linkedin": "https://linkedin.com/in/janesmith"
            }
        },
        {
            "name": "Mike Johnson",
            "role": "Lead Developer",
            "social": {
                "github": "https://github.com/mikejohnson",
                "twitter": "https://twitter.com/mikejohnson"
            }
        },
        {
            "name": "Sarah Williams",
            "role": "UI/UX Designer",
            "social": {
                "linkedin": "https://linkedin.com/in/sarahwilliams"
            }
        }
    ]

    return templates.TemplateResponse(
        "public/about.html",
        {
            "request": request,
            "team": team,
        }
    )


# ==========================================================
# PRIVACY POLICY PAGE
# ==========================================================

@router.get(
    "/privacy",
    response_class=HTMLResponse,
)
async def privacy_page(request: Request):
    """
    Halaman kebijakan privasi.
    """
    return templates.TemplateResponse(
        "public/privacy.html",
        {
            "request": request,
        }
    )

# ==========================================================
# TERMS OF SERVICE PAGE
# ==========================================================

@router.get(
    "/terms",
    response_class=HTMLResponse,
)
async def terms_page(request: Request):
    """
    Halaman syarat dan ketentuan.
    """
    return templates.TemplateResponse(
        "public/terms.html",
        {
            "request": request,
        }
    )



from fastapi import Request, Form
from fastapi.responses import HTMLResponse
from app.core.templates import templates
from app.utils.logger import log

# ==========================================================
# CONTACT PAGE
# ==========================================================

@router.get(
    "/contact",
    response_class=HTMLResponse,
)
async def contact_page(request: Request):
    """
    Halaman kontak.
    """
    return templates.TemplateResponse(
        "public/contact.html",
        {
            "request": request,
            "success": False,
        }
    )


@router.post(
    "/contact",
    response_class=HTMLResponse,
)
async def contact_submit(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    subject: str = Form(...),
    message: str = Form(...),
    website: str = Form(""),
):
    """
    Proses pengiriman pesan kontak.
    """
    # Honeypot check (jika website terisi, itu bot)
    if website:
        log.warning(f"Bot detected in contact form: {email}")
        return templates.TemplateResponse(
            "public/contact.html",
            {
                "request": request,
                "success": False,
                "error": "Terjadi kesalahan. Silakan coba lagi.",
            }
        )

    try:
        # TODO: Kirim email ke admin atau simpan ke database
        # Contoh: send_contact_email(name, email, subject, message)

        log.info(f"Contact form submitted: {name} ({email}) - {subject}")

        return templates.TemplateResponse(
            "public/contact.html",
            {
                "request": request,
                "success": True,
            }
        )

    except Exception as e:
        log.error(f"Contact form error: {e}", exc_info=True)

        return templates.TemplateResponse(
            "public/contact.html",
            {
                "request": request,
                "success": False,
                "error": "Terjadi kesalahan. Silakan coba lagi nanti.",
                "form_data": {
                    "name": name,
                    "email": email,
                    "subject": subject,
                    "message": message,
                }
            }
        )
