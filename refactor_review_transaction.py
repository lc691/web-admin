#!/usr/bin/env python3
"""Safely refactor Portal Joki review transaction status handling."""
from __future__ import annotations

import ast
import os
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REVIEW_REPO_DIR = ROOT / "app/portal_joki/repositories/reviews"
SERVICE_DIR = ROOT / "app/portal_joki/services/reviews"
APPROVE_FILE = SERVICE_DIR / "approve_service.py"
REVISION_FILE = SERVICE_DIR / "revision_service.py"
LEGACY_FILE = SERVICE_DIR / "transaction_operations.py"
NEW_REPO_FILE = REVIEW_REPO_DIR / "review_transaction_repository.py"

REPO_SOURCE = r'''"""Repository untuk transaksi atomik Review dan Penugasan Portal Joki."""

from typing import Optional, Tuple

from app.core.database import get_db_cursor


def create_review_and_update_status(
    *,
    penugasan_id: int,
    review_status: int,
    assignment_status: int,
    komentar: Optional[str],
    reviewed_by: str,
    require_upload: bool = True,
) -> Tuple[Optional[int], Optional[str]]:
    """Simpan review dan perbarui status penugasan dalam satu transaksi."""
    if review_status not in (1, 2, 3):
        return None, "Status review tidak valid."

    if assignment_status not in (2, 3):
        return None, "Status penugasan tidak valid."

    with get_db_cursor(commit=True) as (cur, _conn):
        cur.execute(
            "SELECT id, status FROM portal_joki_penugasan WHERE id = %s FOR UPDATE",
            (penugasan_id,),
        )
        assignment = cur.fetchone()
        if not assignment:
            return None, "Penugasan tidak ditemukan."

        current_status = assignment[1]
        if current_status == 3:
            return None, "Penugasan sudah selesai."

        if require_upload:
            cur.execute(
                "SELECT EXISTS (SELECT 1 FROM portal_joki_upload WHERE penugasan_id = %s)",
                (penugasan_id,),
            )
            if not cur.fetchone()[0]:
                return None, "Belum ada upload untuk penugasan ini. Upload terlebih dahulu."

        cur.execute(
            """INSERT INTO portal_joki_review
               (penugasan_id, status, komentar, reviewed_by, reviewed_at)
               VALUES (%s, %s, %s, %s, NOW()) RETURNING id""",
            (penugasan_id, review_status, komentar, reviewed_by),
        )
        row = cur.fetchone()
        if not row:
            raise RuntimeError("Database tidak mengembalikan ID review.")
        review_id = row[0]

        cur.execute(
            """UPDATE portal_joki_penugasan
               SET status = %s, updated_at = NOW(), updated_by = %s
               WHERE id = %s""",
            (assignment_status, reviewed_by, penugasan_id),
        )
        if cur.rowcount != 1:
            raise RuntimeError("Status penugasan gagal diperbarui.")

        return review_id, None
'''

LEGACY_SOURCE = r'''"""Compatibility wrapper untuk operasi transaksi Review versi lama."""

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
'''

class RefactorError(RuntimeError):
    pass


def read_text(path: Path) -> str:
    if not path.is_file():
        raise RefactorError(f"File tidak ditemukan: {path.relative_to(ROOT)}")
    return path.read_text(encoding="utf-8")


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise RefactorError(
            f"Pola {label} harus ditemukan tepat 1 kali, ditemukan {count}. "
            "Tidak ada perubahan yang diterapkan."
        )
    return source.replace(old, new, 1)


def validate_python(path: Path, source: str) -> None:
    try:
        ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        raise RefactorError(
            f"Syntax error pada {path.relative_to(ROOT)}:{exc.lineno}: {exc.msg}"
        ) from exc


def main() -> int:
    if not (ROOT / "app").is_dir():
        raise RefactorError("Script harus diletakkan di root proyek /opt/web-admin.")

    approve_original = read_text(APPROVE_FILE)
    revision_original = read_text(REVISION_FILE)

    old_import = (
        "from app.portal_joki.services.reviews.transaction_operations "
        "import create_review_and_update_status"
    )
    new_import = (
        "from app.portal_joki.repositories.reviews.review_transaction_repository "
        "import create_review_and_update_status"
    )

    approve_updated = replace_once(approve_original, old_import, new_import, "import ApproveService")
    approve_updated = replace_once(
        approve_updated,
        "status=ApproveService.STATUS_SELESAI,",
        "review_status=1,\n                assignment_status=ApproveService.STATUS_SELESAI,",
        "parameter transaksi ApproveService",
    )

    revision_updated = replace_once(revision_original, old_import, new_import, "import RevisiService")
    revision_updated = replace_once(
        revision_updated,
        "status=RevisiService.STATUS_REVISI,",
        "review_status=RevisiService.STATUS_REVISI,\n                assignment_status=RevisiService.STATUS_REVISI,",
        "parameter transaksi RevisiService",
    )

    planned = {
        APPROVE_FILE: approve_updated,
        REVISION_FILE: revision_updated,
        NEW_REPO_FILE: REPO_SOURCE,
        LEGACY_FILE: LEGACY_SOURCE,
    }
    for path, content in planned.items():
        validate_python(path, content)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_root = ROOT / "backups" / f"review_transaction_refactor_{stamp}"
    backup_root.mkdir(parents=True, exist_ok=False)
    for path in planned:
        if path.exists():
            target = backup_root / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)

    originals = {path: path.read_bytes() if path.exists() else None for path in planned}
    try:
        for path, content in planned.items():
            atomic_write(path, content)
        for path in planned:
            validate_python(path, read_text(path))
    except Exception:
        for path, content in originals.items():
            if content is None:
                path.unlink(missing_ok=True)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
        print(f"GAGAL. Rollback selesai. Backup: {backup_root}", file=sys.stderr)
        raise

    print("BERHASIL: refactor transaksi Review selesai.")
    print(f"Backup: {backup_root.relative_to(ROOT)}")
    print("File diperbarui:")
    for path in planned:
        print(f"  - {path.relative_to(ROOT)}")
    print("Pemetaan: Approve review=1/penugasan=3; Revisi review=2/penugasan=2")
    print("Semua file lolos pemeriksaan syntax. Database tidak diubah.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RefactorError as exc:
        print(f"DIBATALKAN: {exc}", file=sys.stderr)
        raise SystemExit(1)
