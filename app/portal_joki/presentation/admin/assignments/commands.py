"""
Endpoint mutasi Penugasan Portal Joki.

Tanggung jawab:
- Membuat penugasan baru.
- Memperbarui data penugasan.
- Menghapus penugasan.
- Mengubah status penugasan.
- Mengirim notifikasi berdasarkan perubahan status.
"""

import uuid
from datetime import timedelta

from fastapi import APIRouter, Form, Request
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin

from app.portal_joki.services.assignments.create_service import CreateService
from app.portal_joki.services.assignments.delete_service import DeleteService
from app.portal_joki.services.assignments.progress_service import ProgressService
from app.portal_joki.services.assignments.update_service import UpdateService
from app.portal_joki.services.notifications.notifications_service import (
    NotificationService,
)

from app.portal_joki.presentation.admin.assignments.helpers import (
    get_status_color,
    get_status_label,
    parse_date,
    redirect_with_message,
)

from app.utils.logger import log

router = APIRouter()


# ============================================================
# 1. CREATE PENUGASAN
# ============================================================

@router.post("/create", name="portal_joki_admin_penugasan_create_post")
async def penugasan_create(
    request: Request,
    tanggal: str = Form(...),
    joki_id: int = Form(...),
    kloter_id: int = Form(...),
    absen_awal: int = Form(...),
    absen_akhir: int = Form(...),
    target_judul: int = Form(...),
    instruksi: str = Form(...),
    deadline: str | None = Form(None),
    csrf_token: str = Form(""),
):
    """Menyimpan penugasan baru."""

    # Validasi hak akses Admin dan token CSRF.
    admin = require_admin(request)
    require_csrf_token(request, csrf_token)

    try:
        # Konversi tanggal dan tentukan deadline default.
        tanggal_date = parse_date(tanggal)
        deadline_date = parse_date(deadline) or (
            tanggal_date + timedelta(days=2)
        )

        log.info(
            "DEBUG CREATE PENUGASAN: deadline_raw=%r, deadline_parsed=%r",
            deadline,
            deadline_date,
        )

        # Validasi rentang nomor absen.
        if absen_awal < 1 or absen_akhir < absen_awal:
            return redirect_with_message(
                "/admin/portal-joki/penugasan/create",
                "error",
                "Rentang nomor absen tidak valid.",
            )

        # Validasi target judul.
        if target_judul < 1:
            return redirect_with_message(
                "/admin/portal-joki/penugasan/create",
                "error",
                "Target judul minimal 1.",
            )

        # Jalankan proses pembuatan penugasan.
        result = CreateService.execute(
            tanggal=tanggal_date,
            joki_id=joki_id,
            kloter_id=kloter_id,
            absen_awal=absen_awal,
            absen_akhir=absen_akhir,
            target_judul=target_judul,
            instruksi=instruksi,
            deadline=deadline_date,
            created_by=admin.get("username", "admin"),
        )

        if result.success:

            # Kirim notifikasi kepada Joki setelah penugasan berhasil dibuat.
            NotificationService.notify_assignment(
                result.penugasan_id,
                joki_id,
            )

            return redirect_with_message(
                f"/admin/portal-joki/penugasan/{result.penugasan_id}",
                "success",
                "Penugasan berhasil dibuat",
            )

        return redirect_with_message(
            "/admin/portal-joki/penugasan/create",
            "error",
            result.message,
        )

    except ValueError:
        return redirect_with_message(
            "/admin/portal-joki/penugasan/create",
            "error",
            "Format tanggal atau deadline harus YYYY-MM-DD.",
        )

    except Exception:
        log.exception("Failed to create penugasan")

        return redirect_with_message(
            "/admin/portal-joki/penugasan/create",
            "error",
            "Penugasan gagal dibuat. Periksa data dan coba kembali.",
        )


# ============================================================
# 2. UPDATE PENUGASAN
# ============================================================

@router.post(
    "/{penugasan_id}/update",
    name="portal_joki_admin_penugasan_update_post",
)
async def penugasan_update(
    request: Request,
    penugasan_id: int,
    tanggal: str = Form(...),
    joki_id: int = Form(...),
    kloter_id: int = Form(...),
    absen_awal: int = Form(...),
    absen_akhir: int = Form(...),
    target_judul: int = Form(...),
    instruksi: str = Form(...),
    deadline: str | None = Form(None),
    csrf_token: str = Form(""),
):
    """Memperbarui penugasan yang sudah ada."""

    # Validasi hak akses Admin dan token CSRF.
    admin = require_admin(request)
    require_csrf_token(request, csrf_token)

    edit_url = f"/admin/portal-joki/penugasan/{penugasan_id}/edit"

    try:
        # Konversi tanggal.
        tanggal_date = parse_date(tanggal)
        deadline_date = parse_date(deadline)

        # Validasi rentang nomor absen.
        if absen_awal < 1 or absen_akhir < absen_awal:
            return redirect_with_message(
                edit_url,
                "error",
                "Rentang nomor absen tidak valid.",
            )

        # Validasi target judul.
        if target_judul < 1:
            return redirect_with_message(
                edit_url,
                "error",
                "Target judul minimal 1.",
            )

        # Jalankan proses pembaruan penugasan.
        result = UpdateService.execute(
            penugasan_id=penugasan_id,
            tanggal=tanggal_date,
            joki_id=joki_id,
            kloter_id=kloter_id,
            absen_awal=absen_awal,
            absen_akhir=absen_akhir,
            target_judul=target_judul,
            instruksi=instruksi,
            deadline=deadline_date,
            updated_by=admin.get("username", "admin"),
        )

        if result.success:
            return redirect_with_message(
                f"/admin/portal-joki/penugasan/{penugasan_id}",
                "success",
                "Penugasan berhasil diperbarui",
            )

        return redirect_with_message(
            edit_url,
            "error",
            result.message,
        )

    except ValueError:
        return redirect_with_message(
            edit_url,
            "error",
            "Format tanggal atau deadline harus YYYY-MM-DD.",
        )

    except Exception:
        log.exception(
            "Failed to update penugasan: ID=%s",
            penugasan_id,
        )

        return redirect_with_message(
            edit_url,
            "error",
            "Penugasan gagal diperbarui.",
        )


# ============================================================
# 3. DELETE PENUGASAN
# ============================================================

@router.post(
    "/{penugasan_id}/delete",
    name="portal_joki_admin_penugasan_delete_post",
)
async def penugasan_delete(
    request: Request,
    penugasan_id: int,
    csrf_token: str = Form(""),
):
    """Menghapus penugasan dan data terkait sesuai aturan service."""

    # Validasi hak akses Admin dan token CSRF.
    require_admin(request)
    require_csrf_token(request, csrf_token)

    try:
        # Jalankan proses penghapusan beserta data terkait.
        result = DeleteService.execute(
            penugasan_id=penugasan_id,
            force=True,
            delete_related=True,
        )

        if result.success:
            return redirect_with_message(
                "/admin/portal-joki/penugasan",
                "success",
                "Penugasan berhasil dihapus",
            )

        return redirect_with_message(
            f"/admin/portal-joki/penugasan/{penugasan_id}",
            "error",
            result.message,
        )

    except Exception:
        log.exception(
            "Failed to delete penugasan: ID=%s",
            penugasan_id,
        )

        return redirect_with_message(
            f"/admin/portal-joki/penugasan/{penugasan_id}",
            "error",
            "Penugasan gagal dihapus.",
        )


# ============================================================
# 4. UPDATE STATUS PENUGASAN
# ============================================================

@router.post(
    "/{penugasan_id}/status",
    name="portal_joki_admin_penugasan_status",
)
async def penugasan_update_status(
    request: Request,
    penugasan_id: int,
    status: int = Form(...),
):
    """Mengubah status penugasan dan mengirim notifikasi kepada Joki."""

    admin = require_admin(request)

    require_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", ""),
    )

    try:
        # ============================================================
        # 1. VALIDASI STATUS
        # ============================================================

        if status not in (0, 1, 2, 3):
            return JSONResponse(
                {
                    "success": False,
                    "error": "Status penugasan tidak valid.",
                },
                status_code=422,
            )

        # ============================================================
        # 2. UPDATE STATUS
        # ============================================================

        admin_username = admin.get("username", "admin")

        result = ProgressService.execute(
            penugasan_id=penugasan_id,
            status=status,
            updated_by=admin_username,
            force=True,
        )

        if not result.success:
            return JSONResponse(
                {
                    "success": False,
                    "error": result.message,
                },
                status_code=400,
            )

        # ============================================================
        # 3. AMBIL INFORMASI PERUBAHAN
        # ============================================================

        old_status = result.old_status
        new_status = result.status

        data = getattr(result, "data", None) or {}

        joki_id = data.get("joki_id")

        # ============================================================
        # 4. NOTIFIKASI
        # ============================================================

        # Hanya kirim jika status benar-benar berubah.
        if old_status != new_status and joki_id:

            # ID unik untuk setiap transisi status.
            # Memungkinkan Revisi berulang menghasilkan notifikasi baru.
            transition_id = uuid.uuid4().hex

            # Admin meminta Joki melakukan revisi.
            if new_status == ProgressService.STATUS_REVISI:

                NotificationService.notify_status_revision(
                    assignment_id=penugasan_id,
                    joki_id=int(joki_id),
                    transition_id=transition_id,
                )

            # Admin menyetujui pekerjaan.
            elif new_status == ProgressService.STATUS_SELESAI:

                NotificationService.notify_status_approval(
                    assignment_id=penugasan_id,
                    joki_id=int(joki_id),
                    transition_id=transition_id,
                )

        # ============================================================
        # 5. RESPONSE
        # ============================================================

        return JSONResponse(
            {
                "success": True,
                "message": result.message,
                "status": result.status,
                "status_label": get_status_label(result.status),
                "status_color": get_status_color(result.status),
                "warnings": getattr(result, "warnings", []),
            }
        )

    except Exception:
        log.exception(
            "Failed to update penugasan status: ID=%s",
            penugasan_id,
        )

        return JSONResponse(
            {
                "success": False,
                "error": "Gagal memperbarui status penugasan.",
            },
            status_code=500,
        )
