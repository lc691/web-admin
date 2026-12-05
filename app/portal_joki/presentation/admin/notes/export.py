import csv
import io
from datetime import date
from fastapi import APIRouter
from fastapi.responses import Response
from app.portal_joki.presentation.admin.notes.dependencies import CatatanRepository
from app.portal_joki.presentation.admin.notes.helpers import validate_tanggal

router = APIRouter()

@router.get("/export")
def export_csv(tanggal: str | None = None):
    if tanggal is None:
        tanggal = date.today().isoformat()
    validate_tanggal(tanggal)
    result = CatatanRepository.get_all(tanggal=tanggal, page=1, per_page=100000)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Tanggal", "Joki", "Kloter", "Jumlah Judul",
        "Harga per Judul", "Total", "Keterangan",
    ])
    for item in result["items"]:
        writer.writerow([
            item["id"], item["tanggal"], item["nama_joki"],
            item["nama_kloter"], item["jumlah_judul"],
            item["harga_per_judul"],
            item["jumlah_judul"] * item["harga_per_judul"],
            item["keterangan"] or "",
        ])
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=catatan_{tanggal}.csv"},
    )
