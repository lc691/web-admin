from app.portal_joki.repositories.recaps.common_queries import build_filter, fetch_one


def get_today():
    return fetch_one(
        """
        SELECT
            COUNT(*) AS transaksi,
            COALESCE(SUM(
                p.target_judul * (p.absen_akhir - p.absen_awal + 1)
            ), 0) AS judul,
            COALESCE(SUM(
                p.target_judul * (p.absen_akhir - p.absen_awal + 1)
                * COALESCE(j.harga_per_judul, 0)
            ), 0) AS pendapatan
        FROM portal_joki_penugasan p
        JOIN joki j ON j.id = p.joki_id
        WHERE p.tanggal = CURRENT_DATE
        """
    )


def get_total(periode, tanggal=None, bulan=None, tahun=None):
    where_sql, params = build_filter(
        periode,
        tanggal,
        bulan,
        tahun,
        alias="p",
    )
    return fetch_one(
        f"""
        SELECT
            COUNT(*) AS total_transaksi,
            COUNT(DISTINCT p.joki_id) AS total_joki,
            COUNT(DISTINCT p.kloter_id) AS total_kloter,
            COALESCE(SUM(
                p.target_judul * (p.absen_akhir - p.absen_awal + 1)
            ), 0) AS total_judul,
            COALESCE(SUM(
                p.target_judul * (p.absen_akhir - p.absen_awal + 1)
                * COALESCE(j.harga_per_judul, 0)
            ), 0) AS total_pendapatan
        FROM portal_joki_penugasan p
        JOIN joki j ON j.id = p.joki_id
        {where_sql}
        """,
        params,
    )
