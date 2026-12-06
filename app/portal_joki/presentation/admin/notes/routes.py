from datetime import date

from fastapi import APIRouter, Query, Request
from fastapi.responses import HTMLResponse

from app.portal_joki.presentation.admin.notes.dependencies import (
    templates,
    CatatanRepository,
    RekapRepository,
    JokiRepository,
    KloterRepository,
)
from app.portal_joki.presentation.admin.notes.helpers import validate_tanggal


# ============================================================
# ROUTER
# ============================================================

router = APIRouter()


# ============================================================
# HALAMAN UTAMA CATATAN HARIAN
# ============================================================

@router.get("/", response_class=HTMLResponse)
def index(
    request: Request,
    tanggal: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    """
    Menampilkan halaman Catatan Harian.

    Proses:
    1. Menentukan tanggal yang akan ditampilkan.
    2. Memvalidasi format tanggal.
    3. Mengambil data catatan berdasarkan tanggal dan halaman.
    4. Mengambil rekap pendapatan harian.
    5. Mengambil daftar penugasan yang belum dicatat.
    6. Menghitung statistik penugasan.
    7. Mengirim seluruh data ke template.
    """

    # --------------------------------------------------------
    # 1. Menentukan tanggal aktif
    # --------------------------------------------------------

    # Jika tanggal tidak dikirim melalui URL, gunakan tanggal hari ini.
    if tanggal is None:
        tanggal = date.today().isoformat()

    # Memastikan tanggal memiliki format dan nilai yang valid.
    validate_tanggal(tanggal)

    # --------------------------------------------------------
    # 2. Mengambil data catatan harian
    # --------------------------------------------------------

    # Mengambil daftar catatan berdasarkan tanggal dan pagination.
    result = CatatanRepository.get_all(
        tanggal=tanggal,
        page=page,
        per_page=per_page,
    )

    # Mengambil total pendapatan dan rekap transaksi untuk tanggal aktif.
    summary = CatatanRepository.get_summary_by_date(tanggal)

    # --------------------------------------------------------
    # 3. Mengambil penugasan yang belum memiliki catatan
    # --------------------------------------------------------

    available_assignments = CatatanRepository.get_available_assignments(
        tanggal=tanggal,
    )

    # --------------------------------------------------------
    # 4. Menghitung statistik penugasan
    # --------------------------------------------------------

    # Total penugasan merupakan gabungan:
    # - Penugasan yang sudah dicatat.
    # - Penugasan yang belum dicatat.
    #
    # Catatan: result["total"] harus merupakan jumlah seluruh catatan
    # pada tanggal aktif, bukan hanya jumlah data pada halaman saat ini.
    assignment_stats = {
        "total_penugasan": len(available_assignments) + result["total"],
        "belum_dicatat": len(available_assignments),
        "sudah_dicatat": result["total"],
    }

    # --------------------------------------------------------
    # 5. Menampilkan halaman Catatan Harian
    # --------------------------------------------------------

    return templates.TemplateResponse(
        "portal_joki/admin/catatan/index.html",
        {
            # Request wajib disertakan untuk proses rendering template.
            "request": request,

            # Informasi halaman.
            "title": "Catatan Harian",
            "tanggal": tanggal,

            # Informasi pagination.
            "page": page,
            "pagination": result,

            # Data utama tabel catatan.
            "data": result["items"],

            # Rekap transaksi dan pendapatan harian.
            "summary": summary,

            # Data pendukung untuk kebutuhan halaman.
            "joki": JokiRepository.get_active(),
            "kloter": KloterRepository.get_active(),

            # Penugasan yang tersedia untuk dicatat.
            "available_assignments": available_assignments,

            # Statistik penugasan harian.
            "assignment_stats": assignment_stats,
        },
    )
