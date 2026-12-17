from app.portal_joki.repositories.recaps.common_queries import build_join_filter, fetch_all


def get_rekap(periode="harian", tanggal=None, bulan=None, tahun=None, limit=None):
    join_filter, params = build_join_filter(
        periode,
        tanggal,
        bulan,
        tahun,
        "p",
    )
    sql = f"""
        SELECT
            k.id,
            k.kode,
            k.nama,
            COUNT(p.id) AS total_transaksi,
            COUNT(DISTINCT p.joki_id) AS total_joki,
            COALESCE(SUM(
                p.target_judul * (p.absen_akhir - p.absen_awal + 1)
            ), 0) AS jumlah_judul,
            COALESCE(SUM(
                p.target_judul * (p.absen_akhir - p.absen_awal + 1)
                * COALESCE(j.harga_per_judul, 0)
            ), 0) AS total_pendapatan
        FROM kloter k
        LEFT JOIN portal_joki_penugasan p
            ON p.kloter_id = k.id {join_filter}
        LEFT JOIN joki j ON j.id = p.joki_id
        GROUP BY k.id, k.kode, k.nama, k.urutan
        ORDER BY k.urutan ASC
    """
    if limit is not None:
        if int(limit) < 1:
            raise ValueError("Limit harus lebih besar dari 0")
        sql += " LIMIT %s"
        params.append(int(limit))
    return fetch_all(sql, params)
