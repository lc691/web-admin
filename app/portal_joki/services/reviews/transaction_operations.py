"""Compatibility wrapper untuk operasi transaksi Review versi lama."""

from typing import Optional, Tuple

from app.portal_joki.repositories.reviews.review_transaction_repository import (
    create_review_and_update_status as _create_review_and_update_status,
)


def create_review_and_update_status(
    *,
    penugasan_id: int,
    status: int,
    komentar: Optional[str],
    reviewed_by: str,
    require_upload: bool = True,
) -> Tuple[Optional[int], Optional[str]]:
    """Pertahankan kontrak lama dengan meneruskan status yang sama ke dua tabel."""
    return _create_review_and_update_status(
        penugasan_id=penugasan_id,
        review_status=status,
        assignment_status=status,
        komentar=komentar,
        reviewed_by=reviewed_by,
        require_upload=require_upload,
    )
