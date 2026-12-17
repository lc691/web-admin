from app.portal_joki.repositories.recaps.common_queries import build_join_filter, fetch_all


def get_rekap(periode, tanggal=None, bulan=None, tahun=None, limit=None):
    join_filter, params = build_join_filter(
        periode,
        tanggal,
        bulan,
        tahun,
        "p",
    )
    sql = f"""
        SELECT
            j.id,
            j.kode,
            j.nama,
            j.harga_per_judul,
            COUNT(p.id) AS total_transaksi,
            COUNT(DISTINCT p.kloter_id) AS total_kloter,
            COALESCE(SUM(
                p.target_judul * (p.absen_akhir - p.absen_awal + 1)
            ), 0) AS jumlah_judul,
            COALESCE(SUM(
                p.target_judul * (p.absen_akhir - p.absen_awal + 1)
                * COALESCE(j.harga_per_judul, 0)
            ), 0) AS total_pendapatan
        FROM joki j
        LEFT JOIN portal_joki_penugasan p
            ON p.joki_id = j.id {join_filter}
        GROUP BY j.id, j.kode, j.nama, j.harga_per_judul
        ORDER BY total_pendapatan DESC, jumlah_judul DESC, j.nama ASC
    """
    if limit is not None:
        if int(limit) < 1:
            raise ValueError("Limit harus lebih besar dari 0")
        sql += " LIMIT %s"
        params.append(int(limit))
    return fetch_all(sql, params)
