from app.portal_joki.repositories.recaps.common_queries import build_filter, fetch_one

def get_today():
    return fetch_one("""SELECT COUNT(*) AS transaksi, COALESCE(SUM(COALESCE(p.target_judul,c.jumlah_judul)),0) AS judul, COALESCE(SUM(COALESCE(p.target_judul,c.jumlah_judul)*c.harga_per_judul),0) AS pendapatan FROM catatan c LEFT JOIN portal_joki_penugasan p ON p.id=c.penugasan_id WHERE c.tanggal=CURRENT_DATE""")

def get_total(periode, tanggal=None, bulan=None, tahun=None):
    where_sql, params = build_filter(periode, tanggal, bulan, tahun)
    return fetch_one(f"""SELECT COUNT(*) AS total_transaksi, COUNT(DISTINCT c.joki_id) AS total_joki, COUNT(DISTINCT c.kloter_id) AS total_kloter, COALESCE(SUM(COALESCE(p.target_judul,c.jumlah_judul)),0) AS total_judul, COALESCE(SUM(COALESCE(p.target_judul,c.jumlah_judul)*c.harga_per_judul),0) AS total_pendapatan FROM catatan c LEFT JOIN portal_joki_penugasan p ON p.id=c.penugasan_id {where_sql}""", params)
