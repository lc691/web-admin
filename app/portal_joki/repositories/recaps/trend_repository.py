from app.portal_joki.repositories.recaps.common_queries import fetch_all


def get_trend(tahun, bulan=None):
    if not 1 <= int(tahun) <= 9999:
        raise ValueError("Tahun tidak valid")
    sql = """
        SELECT tanggal, COUNT(*) AS transaksi,
               COALESCE(SUM(jumlah_judul), 0) AS judul,
               COALESCE(SUM(jumlah_judul * harga_per_judul), 0) AS pendapatan
        FROM catatan WHERE EXTRACT(YEAR FROM tanggal) = %s
    """
    params = [int(tahun)]
    if bulan is not None:
        if not 1 <= int(bulan) <= 12:
            raise ValueError("Bulan harus antara 1 sampai 12")
        sql += " AND EXTRACT(MONTH FROM tanggal) = %s"
        params.append(int(bulan))
    sql += " GROUP BY tanggal ORDER BY tanggal"
    return fetch_all(sql, params)
