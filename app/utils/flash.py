"""
Flash message utilities - menggunakan cookie sebagai penyimpanan
"""

from fastapi import Request, Response
import json
import base64
from typing import Optional, Dict, Any


def set_flash(
    request: Request,
    message: str,
    category: str = "success",
    response: Optional[Response] = None
):
    """
    Set flash message menggunakan cookie.

    Args:
        request: Request object (digunakan untuk mendapatkan response jika None)
        message: Pesan yang akan ditampilkan
        category: Kategori flash (success, error, warning, info)
        response: Response object (opsional, jika None akan diambil dari request)
    """
    flash_data = {
        "message": message,
        "category": category
    }

    # Encode ke base64
    flash_json = json.dumps(flash_data)
    flash_encoded = base64.b64encode(flash_json.encode()).decode()

    # Jika response tidak diberikan, coba ambil dari request.state
    if response is None:
        # Cek apakah ada response di request state (untuk kasus redirect)
        if hasattr(request.state, "_response"):
            response = request.state._response
        else:
            # Buat response kosong jika tidak ada
            response = Response()

    response.set_cookie(
        key="_flash",
        value=flash_encoded,
        max_age=5,  # Hanya bertahan 5 detik
        path="/",
        httponly=True,
        samesite="lax"
    )


def get_flash(request: Request) -> Optional[Dict[str, Any]]:
    """
    Get flash message dari cookie dan hapus cookie.

    Args:
        request: Request object

    Returns:
        dict: {'message': str, 'category': str} atau None jika tidak ada
    """
    flash_encoded = request.cookies.get("_flash")

    if not flash_encoded:
        return None

    try:
        flash_json = base64.b64decode(flash_encoded.encode()).decode()
        flash_data = json.loads(flash_json)

        # Hapus cookie dengan membuat response
        response = Response()
        response.delete_cookie("_flash", path="/")

        return flash_data
    except Exception as e:
        return None


# Fungsi helper untuk digunakan di routes yang melakukan redirect
def set_flash_for_redirect(request: Request, message: str, category: str = "success"):
    """
    Set flash message untuk redirect.
    Karena RedirectResponse tidak bisa langsung set cookie, kita simpan di request state.
    """
    flash_data = {
        "message": message,
        "category": category
    }
    flash_json = json.dumps(flash_data)
    flash_encoded = base64.b64encode(flash_json.encode()).decode()

    # Simpan di request state untuk diambil di middleware
    request.state._flash = flash_encoded


# Fungsi middleware untuk menambahkan flash cookie ke response
async def flash_middleware(request: Request, call_next):
    """Middleware untuk menangani flash message pada redirect"""
    response = await call_next(request)

    # Jika ada flash di request state, tambahkan ke cookie
    if hasattr(request.state, "_flash"):
        flash_encoded = request.state._flash
        response.set_cookie(
            key="_flash",
            value=flash_encoded,
            max_age=5,
            path="/",
            httponly=True,
            samesite="lax"
        )

    return response


# Alternatif: Menggunakan query parameter (lebih sederhana)
def set_flash_url(url: str, message: str, category: str = "success") -> str:
    """Tambahkan flash message ke URL sebagai query parameter"""
    from urllib.parse import quote

    flash_data = f"{category}:{message}"
    flash_encoded = quote(flash_data)

    if "?" in url:
        return f"{url}&flash={flash_encoded}"
    else:
        return f"{url}?flash={flash_encoded}"


def get_flash_from_url(request: Request) -> Optional[Dict[str, Any]]:
    """Get flash message dari query parameter"""
    from urllib.parse import unquote

    flash_encoded = request.query_params.get("flash")

    if not flash_encoded:
        return None

    try:
        flash_data = unquote(flash_encoded)
        if ":" in flash_data:
            category, message = flash_data.split(":", 1)
            return {"category": category, "message": message}
        return {"category": "info", "message": flash_data}
    except Exception:
        return None
