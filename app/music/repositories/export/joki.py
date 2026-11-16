"""
Repository data joki untuk konfigurasi export.
"""

from app.core.database import get_dict_cursor


def get_active_joki() -> list[dict]:
    """Ambil joki aktif; kode selalu bersumber dari database."""
    with get_dict_cursor() as (cursor, _):
        cursor.execute(
            """
            SELECT id, nama, kode
            FROM joki
            WHERE aktif = TRUE
            ORDER BY id
            """
        )
        return cursor.fetchall()


def normalize_joki_allocations(raw_allocations: list[dict]) -> list[dict]:
    """
    Validasi alokasi dari frontend dan kembalikan konfigurasi kanonis.
    Frontend hanya mengirim joki_id dan jumlah_lagu; kode tidak dipercaya
    dari request, melainkan dibaca ulang dari database.
    """
    if not isinstance(raw_allocations, list):
        raise ValueError("Format alokasi joki tidak valid.")

    active_joki = get_active_joki()
    by_id = {int(row["id"]): row for row in active_joki}
    seen = set()
    normalized = []

    for item in raw_allocations:
        if not isinstance(item, dict):
            raise ValueError("Data alokasi joki tidak valid.")

        try:
            joki_id = int(item.get("joki_id"))
            jumlah = int(item.get("jumlah_lagu", 0))
        except (TypeError, ValueError):
            raise ValueError("ID joki dan jumlah lagu harus berupa angka.")

        if joki_id in seen:
            raise ValueError(f"Joki ID {joki_id} dikirim lebih dari sekali.")
        seen.add(joki_id)

        if jumlah < 0:
            raise ValueError("Jumlah lagu tidak boleh negatif.")

        if joki_id not in by_id:
            raise ValueError(f"Joki ID {joki_id} tidak ditemukan atau tidak aktif.")

        if jumlah == 0:
            continue

        row = by_id[joki_id]
        kode = (row.get("kode") or "").strip().upper()
        if not kode:
            raise ValueError(f"Kode joki {row.get('nama') or joki_id} belum diisi.")

        normalized.append({
            "joki_id": joki_id,
            "kode": kode,
            "jumlah_lagu": jumlah,
        })

    if not normalized:
        raise ValueError("Isi jumlah lagu minimal satu joki.")

    return normalized
