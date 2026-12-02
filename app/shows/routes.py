import hashlib
import logging
import mimetypes
import os
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

from fastapi import APIRouter, Form, HTTPException, Request, status, Query
from fastapi.responses import HTMLResponse, RedirectResponse

from app.core.templates import templates
from app.core.database import get_dict_cursor

from .file_import import import_show_files
from .service import (
    bulk_update_shows,
    create_show,
    delete_show,
    get_show,
    list_shows,
    search_shows,
    update_show,
)
from .validators import is_valid_url

logger = logging.getLogger(__name__)
router = APIRouter()


# ==========================================================
# HELPERS
# ==========================================================

def validate_show_data(data: dict) -> bool:
    """Centralized validation for show data."""
    title = data.get("title", "").strip()
    if not title:
        raise HTTPException(400, "Judul wajib diisi")

    if len(title) < 3:
        raise HTTPException(400, "Judul minimal 3 karakter")

    if len(title) > 255:
        raise HTTPException(400, "Judul maksimal 255 karakter")

    if data.get("source_id") and not isinstance(data["source_id"], int):
        raise HTTPException(400, "Source ID tidak valid")

    return True


# Thumbnail lokal disimpan di app/static/uploads/posters dan diakses melalui /static/uploads/posters.
MAX_THUMBNAIL_BYTES = 8 * 1024 * 1024

THUMBNAIL_EXTENSIONS = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}

THUMBNAIL_ALLOWED_HOSTS = {
    host.strip().lower()
    for host in os.getenv(
        "THUMBNAIL_ALLOWED_HOSTS",
        "cdn.temandrama.web.id,hwztchapter.dramaboxdb.com,awscover.netshort.com",
    ).split(",")
    if host.strip()
}

ALLOWED_THUMBNAIL_PATHS = {
    "cdn.temandrama.web.id": (
        "/posters/series_5635/",
        "/posters/series_5620/",
        "/posters/series_5704/",
    ),

    "hwztchapter.dramaboxdb.com": (
        "/data/cppartner/",
    ),
    "awscover.netshort.com": (
        "/tos-vod-mya-v-da59d5a2040f5f77/ai_poster/",
        "/tos-vod-mya-v-da59d5a2040f5f77/imageG/production/",
    ),
}

def _thumbnail_storage_dir() -> Path:
    """Lokasi penyimpanan thumbnail mengikuti konfigurasi static aplikasi."""
    from app.core.config import settings

    target = Path(settings.STATIC_DIR) / "uploads" / "posters"
    target.mkdir(parents=True, exist_ok=True)
    return target


def _is_local_thumbnail(value: str) -> bool:
    return value.startswith("/static/uploads/posters/") and ".." not in value


def _download_thumbnail(thumbnail_url: str) -> str:
    """
    Unduh thumbnail HTTPS dari host yang diizinkan dan simpan secara lokal.
    Redirect dinonaktifkan agar URL tidak dapat dialihkan ke host lain.
    """
    parsed = urlparse(thumbnail_url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise HTTPException(400, "Thumbnail harus menggunakan URL HTTPS")

    host = parsed.hostname.lower()
    if host not in THUMBNAIL_ALLOWED_HOSTS:
        raise HTTPException(
            400,
            "Host thumbnail belum diizinkan. Atur THUMBNAIL_ALLOWED_HOSTS pada server.",
        )

    allowed_prefixes = ALLOWED_THUMBNAIL_PATHS.get(host, ())

    if not any(parsed.path.startswith(prefix) for prefix in allowed_prefixes):
        raise HTTPException(400, "Path thumbnail tidak diizinkan")

    request = urllib.request.Request(
        thumbnail_url,
        headers={"User-Agent": "DramaStream-Thumbnail/1.0", "Accept": "image/*"},
        method="GET",
    )

    class _NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    opener = urllib.request.build_opener(_NoRedirect)
    try:
        with opener.open(request, timeout=10) as response:
            content_type = response.headers.get_content_type().lower()
            if content_type not in THUMBNAIL_EXTENSIONS:
                raise HTTPException(400, "Sumber tidak mengembalikan format gambar yang didukung")

            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > MAX_THUMBNAIL_BYTES:
                raise HTTPException(413, "Ukuran thumbnail maksimal 8 MB")

            image_bytes = response.read(MAX_THUMBNAIL_BYTES + 1)
    except HTTPException:
        raise
    except urllib.error.HTTPError as exc:
        logger.warning("Thumbnail source rejected request: host=%s status=%s", host, exc.code)
        raise HTTPException(
            400,
            "Gambar tidak dapat diunduh dari sumber. Pastikan sumber mengizinkan pengunduhan atau unggah gambar yang Anda miliki.",
        ) from exc
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        logger.warning("Failed to download thumbnail from host=%s: %s", host, exc)
        raise HTTPException(400, "Gagal mengambil thumbnail dari sumber") from exc

    if not image_bytes or len(image_bytes) > MAX_THUMBNAIL_BYTES:
        raise HTTPException(413, "Ukuran thumbnail kosong atau melebihi 8 MB")

    # Validasi signature file; jangan hanya mempercayai Content-Type dari server.
    signatures = {
        "image/jpeg": image_bytes.startswith(b"\xff\xd8\xff"),
        "image/png": image_bytes.startswith(b"\x89PNG\r\n\x1a\n"),
        "image/webp": (
            len(image_bytes) >= 12
            and image_bytes[:4] == b"RIFF"
            and image_bytes[8:12] == b"WEBP"
        ),
        "image/gif": image_bytes.startswith((b"GIF87a", b"GIF89a")),
    }

    # Deteksi format gambar berdasarkan signature aktual.
    actual_content_type = next(
        (
            mime
            for mime, is_valid in signatures.items()
            if is_valid
        ),
        None,
    )

    if actual_content_type is None:
        raise HTTPException(
            400,
            "Isi file tidak cocok dengan format gambar",
        )

    # Gunakan ekstensi berdasarkan format gambar sebenarnya,
    # bukan Content-Type dari server CDN.
    extension = THUMBNAIL_EXTENSIONS[actual_content_type]

    digest = hashlib.sha256(thumbnail_url.encode("utf-8")).hexdigest()
    filename = f"{digest}{extension}"
    target = _thumbnail_storage_dir() / filename

    if not target.exists():
        target.write_bytes(image_bytes)

    return f"/static/uploads/posters/{filename}"


async def resolve_thumbnail_for_web(thumbnail_url: str | None):
    """Untuk form edit: gunakan thumbnail lokal bila berhasil; jangan gagalkan halaman jika sumber lama menolak."""
    if not thumbnail_url:
        return None
    if _is_local_thumbnail(thumbnail_url):
        return thumbnail_url
    try:
        return _download_thumbnail(thumbnail_url)
    except HTTPException as exc:
        logger.warning("Thumbnail preview remains external: %s", exc.detail)
        return thumbnail_url

def normalize_thumbnail_for_storage(
    thumbnail_url: str | None,
) -> str | None:
    """Simpan img.mebilu.com sebagai URL eksternal.
    Unduh thumbnail dari host CDN lain yang diizinkan ke penyimpanan lokal.
    """
    if not thumbnail_url or not thumbnail_url.strip():
        return None

    clean_url = thumbnail_url.strip()

    # Thumbnail yang sudah tersimpan secara lokal
    if _is_local_thumbnail(clean_url):
        return clean_url

    # Validasi format URL
    if not is_valid_url(clean_url):
        raise HTTPException(400, "Thumbnail URL tidak valid")

    parsed = urlparse(clean_url)
    host = (parsed.hostname or "").lower()

    # img.mebilu.com: gunakan URL eksternal, jangan unduh
    if host == "img.mebilu.com":
        if parsed.scheme != "https":
            raise HTTPException(
                400,
                "Thumbnail img.mebilu.com harus menggunakan HTTPS",
            )

        return clean_url

    # Host lainnya mengikuti mekanisme unduh lokal
    return _download_thumbnail(clean_url)


def get_sources() -> list[dict]:
    """Get all request sources for dropdown."""
    with get_dict_cursor() as (cur, _):
        cur.execute("SELECT id, label FROM request_sources ORDER BY label ASC")
        return cur.fetchall()


# ==========================================================
# LIST SHOWS (DENGAN PAGINATION)
# ==========================================================
@router.get("/shows", response_class=HTMLResponse)
async def show_list(
    request: Request,
    page: int = Query(1, ge=1, description="Halaman"),
    per_page: int = Query(20, ge=5, le=100, description="Jumlah per halaman"),
    search: str | None = Query(None, description="Cari berdasarkan judul/genre"),
):
    result = list_shows(
        page=page,
        per_page=per_page,
        search=search,
        include_stats=True,  # Set False untuk lebih cepat
    )

    return templates.TemplateResponse(
        "shows/list.html",
        {
            "request": request,
            "shows": result["data"],
            "total": result["total"],
            "page": result["page"],
            "per_page": result["per_page"],
            "total_pages": result["total_pages"],
            "search": search,
        },
    )


# ==========================================================
# SHOWS API (JSON)
# ==========================================================
@router.get("/shows/api")
async def shows_api(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=5, le=100),
    search: str | None = None,
):
    result = list_shows(page=page, per_page=per_page, search=search)
    return result

# ==========================================================
# ADD SHOW FORM
# ==========================================================
@router.get("/shows/add", response_class=HTMLResponse)
async def add_show_form(request: Request):
    return templates.TemplateResponse(
        "shows/add.html",
        {
            "request": request,
            "show": None,
            "sources": get_sources(),
        },
    )


# ==========================================================
# CREATE SHOW
# ==========================================================
@router.post("/shows/add")
async def create_show_post(
    title: str = Form(...),
    sinopsis: str = Form(""),
    genre: str = Form(""),
    source_id: int = Form(...),
    hashtags: str = Form(""),
    thumbnail_url: str = Form(""),
    is_adult: int | None = Form(None),
):
    title = title.strip()
    if not title:
        raise HTTPException(400, "Judul wajib diisi")

    data = {
        "title": title,
        "sinopsis": sinopsis.strip(),
        "genre": genre.strip(),
        "source_id": source_id,
        "hashtags": hashtags.strip(),
        "is_adult": bool(is_adult),
    }

    data["thumbnail_url"] = normalize_thumbnail_for_storage(thumbnail_url)

    # Validate
    validate_show_data(data)

    logger.info(f"Creating show: {title}")
    create_show(data)
    logger.info(f"Show created successfully: {title}")

    return RedirectResponse("/shows", status_code=303)


# ==========================================================
# EDIT SHOW FORM
# ==========================================================
@router.get("/shows/edit/{show_id}", response_class=HTMLResponse)
async def edit_show_form(request: Request, show_id: int):
    show = get_show(show_id)
    if not show:
        raise HTTPException(status_code=404, detail="Show tidak ditemukan")

    shows = list_shows()
    sources = get_sources()

    s = dict(show)
    s["resolved_thumbnail"] = await resolve_thumbnail_for_web(s.get("thumbnail_url"))

    return templates.TemplateResponse(
        "shows/edit.html",
        {
            "request": request,
            "show": s,
            "shows": shows,
            "sources": sources,
        },
    )


# ==========================================================
# UPDATE SHOW
# ==========================================================
@router.post("/shows/edit/{show_id}")
async def update_show_post(
    show_id: int,
    title: str = Form(""),
    sinopsis: str = Form(""),
    genre: str = Form(""),
    source_id: int = Form(...),
    hashtags: str = Form(""),
    thumbnail_url: str = Form(""),
    is_adult: int = Form(0),
):
    data = {}

    if title.strip():
        data["title"] = title.strip()

    data["sinopsis"] = sinopsis.strip()
    data["genre"] = genre.strip()
    data["source_id"] = source_id
    data["hashtags"] = hashtags.strip()

    data["thumbnail_url"] = normalize_thumbnail_for_storage(thumbnail_url)

    data["is_adult"] = bool(int(is_adult))

    # Validate
    if "title" in data:
        validate_show_data(data)

    logger.info(f"Updating show {show_id}")
    update_show(show_id, data)
    logger.info(f"Show {show_id} updated successfully")

    return RedirectResponse("/shows", status_code=303)


# ==========================================================
# BULK EDIT FORM
# ==========================================================
@router.get("/shows/bulk-edit", response_class=HTMLResponse)
def bulk_edit_form(request: Request, ids: str):
    if not ids:
        raise HTTPException(status_code=400, detail="IDs kosong")

    return templates.TemplateResponse(
        "shows/bulk_edit.html",
        {
            "request": request,
            "ids": ids,
            "sources": get_sources(),
        },
    )


# ==========================================================
# BULK EDIT SUBMIT
# ==========================================================
@router.post("/shows/bulk-edit")
async def bulk_edit_shows(
    ids: str = Form(...),
    apply_title: str | None = Form(None),
    title: str | None = Form(None),
    apply_sinopsis: str | None = Form(None),
    sinopsis: str | None = Form(None),
    apply_genre: str | None = Form(None),
    genre: str | None = Form(None),
    apply_source_id: str | None = Form(None),
    source_id: int | None = Form(None),
    apply_hashtags: str | None = Form(None),
    hashtags: str | None = Form(None),
    apply_thumbnail_url: str | None = Form(None),
    thumbnail_url: str | None = Form(None),
    apply_is_adult: str | None = Form(None),
    is_adult: int | None = Form(None),
):
    # -----------------------------
    # Parse & validate IDs
    # -----------------------------
    raw_ids = [i.strip() for i in ids.split(",")]
    id_list = []

    for raw in raw_ids:
        if not raw:
            continue
        if not raw.isdigit():
            raise HTTPException(400, f"ID tidak valid: {raw}")
        id_list.append(int(raw))

    if not id_list:
        raise HTTPException(400, "IDs tidak valid")

    # -----------------------------
    # Build update data
    # -----------------------------
    data: dict = {}

    if apply_title:
        clean = (title or "").strip()
        if not clean:
            raise HTTPException(400, "Judul wajib diisi")
        data["title"] = clean

    if apply_sinopsis:
        data["sinopsis"] = (sinopsis or "").strip() or None

    if apply_genre:
        if not genre:
            raise HTTPException(400, "Genre wajib dipilih")
        data["genre"] = genre

    if apply_source_id:
        if source_id is None:
            raise HTTPException(400, "Source wajib dipilih")
        data["source_id"] = source_id

    if apply_hashtags:
        data["hashtags"] = (hashtags or "").strip() or None

    if apply_thumbnail_url:
        data["thumbnail_url"] = normalize_thumbnail_for_storage(thumbnail_url)

    if apply_is_adult:
        if is_adult not in (0, 1):
            raise HTTPException(400, "Nilai konten dewasa tidak valid")
        data["is_adult"] = bool(is_adult)

    if not data:
        return RedirectResponse("/shows", status_code=303)

    # -----------------------------
    # Call service
    # -----------------------------
    try:
        logger.info(f"Bulk updating {len(id_list)} shows")
        bulk_update_shows(id_list, data)
        logger.info(f"Bulk update completed")
    except ValueError as e:
        raise HTTPException(400, str(e))

    return RedirectResponse("/shows", status_code=303)


# ==========================================================
# BULK DELETE SHOWS
# ==========================================================
@router.post("/shows/bulk-delete")
async def bulk_delete_shows(
    ids: str = Form(...),
):
    """
    Bulk delete multiple shows.
    """
    if not ids:
        raise HTTPException(status_code=400, detail="IDs tidak boleh kosong")

    # Parse IDs
    id_list = [int(i.strip()) for i in ids.split(",") if i.strip().isdigit()]
    if not id_list:
        raise HTTPException(status_code=400, detail="IDs tidak valid")

    # Hapus satu per satu
    deleted = 0
    errors = []

    for show_id in id_list:
        try:
            delete_show(show_id)
            deleted += 1
        except ValueError as e:
            errors.append(f"ID {show_id}: {str(e)}")
        except Exception as e:
            errors.append(f"ID {show_id}: {str(e)}")

    if errors and not deleted:
        raise HTTPException(
            status_code=400,
            detail=f"Gagal menghapus semua show: {', '.join(errors[:3])}"
        )

    # Redirect dengan parameter status
    return RedirectResponse(
        url=f"/shows?deleted={deleted}&errors={len(errors)}",
        status_code=303,
    )

# ==========================================================
# IMPORT FILES
# ==========================================================
@router.post("/shows/{show_id}/import-files")
async def import_files_post(
    request: Request,
    show_id: int,
    source_show_id: int = Form(...),
    message_id: int = Form(...),
):
    if show_id == source_show_id:
        raise HTTPException(
            status_code=400,
            detail="Source dan target show tidak boleh sama",
        )

    inserted = import_show_files(
        source_show_id=source_show_id,
        target_show_id=show_id,
        message_id=message_id,
    )

    logger.info(f"Imported {inserted} files to show {show_id}")

    return RedirectResponse(
        url=f"/shows/edit/{show_id}?imported={inserted}",
        status_code=303,
    )


# =====================================================
# DELETE SHOW
# =====================================================
@router.post("/shows/delete/{show_id}")
async def delete_show_route(show_id: int):
    try:
        logger.info(f"Deleting show {show_id}")
        delete_show(show_id)
        logger.info(f"Show {show_id} deleted successfully")

        return RedirectResponse(url="/shows", status_code=status.HTTP_303_SEE_OTHER)

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    except Exception as e:
        logger.error(f"Error deleting show {show_id}: {str(e)}")
        raise HTTPException(
            status_code=500, detail="Terjadi kesalahan saat menghapus show"
        )
