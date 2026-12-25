"""API khusus Daily Rotation Export.
Terpisah dari mekanisme export lama.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response

from app.core.database import get_dict_cursor

from app.music.repositories.daily_rotation.batches import (
    get_batches,
    get_batch_detail,
    delete_batch,
)

from app.music.services.daily_rotation.service import (
    export_daily_rotation,
)

from app.music.services.daily_rotation.exceptions import (
    NoEligibleSongsError,
)

from app.music.services.daily_rotation.validator import (
    validate_batch_id,
)

from app.music.repositories.daily_rotation.songs import (
    get_rotation_songs,
)

from app.music.repositories.daily_rotation.usage import (
    get_active_title_cooldowns,
    get_used_song_ids,
)

from app.music.services.daily_rotation.rotation import (
    build_rotation,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/daily-rotation",
    tags=["Daily Rotation"],
)


# =========================================================
# EXPORT DAILY ROTATION
# =========================================================

@router.post("/export")
def create_daily_rotation_export(
    target: int | None = Query(
        default=None,
        ge=1,
        le=10000,
        description="Jumlah lagu. Kosong berarti semua stok eligible.",
    ),
):
    """Membuat export Daily Rotation dan mengunduh file TXT."""

    try:
        result = export_daily_rotation(target=target)

    except NoEligibleSongsError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception("Daily Rotation export gagal")

        raise HTTPException(
            status_code=500,
            detail="Terjadi kesalahan saat membuat Daily Rotation export.",
        ) from exc

    filename = f"daily_rotation_batch_{result['batch_id']}.txt"

    return Response(
        content=result["txt"],
        media_type="text/plain; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Daily-Rotation-Batch-ID": str(result["batch_id"]),
            "X-Daily-Rotation-Total": str(result["total_songs"]),
        },
    )

# =========================================================
# STOCK AVAILABILITY
# =========================================================

@router.get("/stock")
def daily_rotation_stock():
    """
    Mengambil jumlah stok lagu yang benar-benar eligible
    untuk Daily Rotation berdasarkan aturan export.
    """

    try:
        with get_dict_cursor() as (cursor, _):

            # Ambil semua lagu yang memiliki YouTube URL
            songs = get_rotation_songs(cursor)

            # Ambil judul yang masih cooldown 72 jam
            cooldown_titles = get_active_title_cooldowns(cursor)
            used_song_ids = get_used_song_ids(cursor)

            # Gunakan selector yang sama dengan proses export
            available_songs = build_rotation(
                songs,
                cooldown_titles,
                None,
                used_song_ids,
            )

            return {
                "success": True,
                "available_songs": len(available_songs),
                "total_songs": len(songs),
                "cooldown_titles": len(cooldown_titles),
            }

    except Exception:
        logger.exception("Gagal mengambil stok Daily Rotation")

        raise HTTPException(
            status_code=500,
            detail="Gagal mengambil stok Daily Rotation.",
        )

# =========================================================
# BATCH HISTORY
# =========================================================

@router.get("/history")
def daily_rotation_history(
    limit: int = Query(
        default=30,
        ge=1,
        le=100,
    ),
):
    """Mengambil daftar riwayat Daily Rotation."""

    with get_dict_cursor() as (cursor, _):
        items = get_batches(cursor, limit)

    return {
        "items": items,
    }


# =========================================================
# BATCH DETAIL
# =========================================================

@router.get("/batches/{batch_id}")
def daily_rotation_batch_detail(
    batch_id: int,
):
    """Mengambil detail lagu dari batch tertentu."""

    try:
        validate_batch_id(batch_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    with get_dict_cursor() as (cursor, _):
        result = get_batch_detail(cursor, batch_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Batch Daily Rotation tidak ditemukan.",
        )

    return result


# =========================================================
# DELETE BATCH
# =========================================================

@router.delete("/batches/{batch_id}")
def delete_daily_rotation_batch(batch_id: int):
    """Menghapus batch beserta detail dan riwayat penggunaannya."""

    try:
        validate_batch_id(batch_id)

        with get_dict_cursor(commit=True) as (cursor, _):
            deleted = delete_batch(
                cursor=cursor,
                batch_id=batch_id,
            )

            if not deleted:
                raise HTTPException(
                    status_code=404,
                    detail="Batch Daily Rotation tidak ditemukan.",
                )

        logger.info(
            "Daily Rotation batch #%s berhasil dihapus",
            batch_id,
        )

        return {
            "success": True,
            "message": "Batch Daily Rotation berhasil dihapus.",
            "batch_id": batch_id,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except HTTPException:
        raise

    except Exception as exc:
        logger.exception(
            "Gagal menghapus Daily Rotation batch #%s",
            batch_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Terjadi kesalahan saat menghapus batch.",
        ) from exc
