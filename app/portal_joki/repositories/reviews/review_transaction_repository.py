"""Transaksi atomik review berdasarkan satu siklus upload."""

from typing import Optional, Tuple
from app.core.database import get_db_cursor


def create_review_and_update_status(
    *, penugasan_id: int, nomor: int, review_status: int,
    assignment_status: int, komentar: Optional[str], reviewed_by: str,
    require_upload: bool = True,
) -> Tuple[Optional[int], Optional[str]]:
    if review_status not in (1, 2, 3):
        return None, "Status review tidak valid."
    if assignment_status not in (0, 1, 2, 3):
        return None, "Status penugasan tidak valid."
    if not isinstance(nomor, int) or nomor < 1:
        return None, "Nomor siklus upload tidak valid."

    with get_db_cursor(commit=True) as (cur, _conn):
        cur.execute(
            "SELECT id, status FROM portal_joki_penugasan WHERE id=%s FOR UPDATE",
            (penugasan_id,),
        )
        assignment = cur.fetchone()
        if not assignment:
            return None, "Penugasan tidak ditemukan."
        if assignment[1] == 3:
            return None, "Penugasan sudah selesai."

        if require_upload:
            cur.execute(
                "SELECT id FROM portal_joki_upload WHERE penugasan_id=%s AND nomor=%s FOR UPDATE",
                (penugasan_id, nomor),
            )
            if not cur.fetchone():
                return None, "Belum ada upload untuk penugasan ini. Upload terlebih dahulu."

        cur.execute(
            "SELECT id FROM portal_joki_review WHERE penugasan_id=%s AND nomor=%s",
            (penugasan_id, nomor),
        )
        if cur.fetchone():
            return None, "Siklus upload ini sudah pernah direview."

        cur.execute(
            """INSERT INTO portal_joki_review
               (penugasan_id, nomor, status, komentar, reviewed_by, reviewed_at)
               VALUES (%s, %s, %s, %s, %s, NOW()) RETURNING id""",
            (penugasan_id, nomor, review_status, komentar, reviewed_by),
        )
        row = cur.fetchone()
        if not row:
            raise RuntimeError("Database tidak mengembalikan ID review.")
        review_id = row[0]

        cur.execute(
            """UPDATE portal_joki_penugasan
               SET status=%s, updated_at=NOW(), updated_by=%s WHERE id=%s""",
            (assignment_status, reviewed_by, penugasan_id),
        )
        if cur.rowcount != 1:
            raise RuntimeError("Status penugasan gagal diperbarui.")
        return review_id, None
