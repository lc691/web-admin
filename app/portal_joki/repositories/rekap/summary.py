from .common import build_filter, fetch_one


def get_today():
    return fetch_one("""
        SELECT COUNT(*) AS transaksi,
               COALESCE(SUM(jumlah_judul), 0) AS judul,
               COALESCE(SUM(jumlah_judul * harga_per_judul), 0) AS pendapatan
        FROM catatan WHERE tanggal = CURRENT_DATE
    """)


def get_total(periode, tanggal=None, bulan=None, tahun=None):
    where_sql, params = build_filter(periode, tanggal, bulan, tahun)
    return fetch_one(f"""
        SELECT COUNT(*) AS total_transaksi,
               COUNT(DISTINCT joki_id) AS total_joki,
               COUNT(DISTINCT kloter_id) AS total_kloter,
               COALESCE(SUM(jumlah_judul), 0) AS total_judul,
               COALESCE(SUM(jumlah_judul * harga_per_judul), 0) AS total_pendapatan
        FROM catatan c {where_sql}
    """, params)
