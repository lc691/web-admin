from app.portal_joki.repositories.recaps.common_queries import build_filter, fetch_all


def export_rekap(periode="harian", tanggal=None, bulan=None, tahun=None):
    where_sql, params = build_filter(periode, tanggal, bulan, tahun, "c")
    return fetch_all(f"""
        SELECT c.tanggal, c.jumlah_judul, c.harga_per_judul,
               c.jumlah_judul * c.harga_per_judul AS total,
               j.kode AS joki_kode, j.nama AS joki_nama,
               k.kode AS kloter_kode, k.nama AS kloter_nama
        FROM catatan c
        LEFT JOIN joki j ON j.id = c.joki_id
        LEFT JOIN kloter k ON k.id = c.kloter_id
        {where_sql}
        ORDER BY c.tanggal DESC, c.id DESC
    """, params)
