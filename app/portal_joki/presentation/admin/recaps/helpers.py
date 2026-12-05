"""Helper bersama untuk halaman Rekap."""

from datetime import date

from fastapi import HTTPException

from app.portal_joki.repositories.recaps.recap_repository import RekapRepository


def resolve_tanggal(tanggal: str | None) -> str:
    """Gunakan tanggal hari ini bila kosong dan validasi format YYYY-MM-DD."""
    if not tanggal:
        return date.today().isoformat()

    try:
        return date.fromisoformat(tanggal).isoformat()
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Format tanggal tidak valid. Gunakan YYYY-MM-DD.",
        )


def get_daily_summary(tanggal: str):
    """Ambil ringkasan harian dari repository yang sudah ada."""
    return RekapRepository.get_total_harian(tanggal=tanggal)


def build_rekap_context(*, tanggal: str, title: str, data):
    return {
        "title": title,
        "tanggal": tanggal,
        "summary": get_daily_summary(tanggal),
        "data": data,
    }
