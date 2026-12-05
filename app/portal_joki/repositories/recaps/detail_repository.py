from app.portal_joki.repositories.recaps.common_queries import build_filter, fetch_all


def get_detail_joki(joki_id, periode="harian", tanggal=None, bulan=None, tahun=None):
    where_sql, params = build_filter(periode, tanggal, bulan, tahun, "c")
    conditions = ["c.joki_id = %s"]
    query_params = [joki_id, *params]
    if where_sql:
        conditions.append(where_sql.replace("WHERE ", "", 1))
    return fetch_all(f"""
        SELECT c.tanggal, c.jumlah_judul, c.harga_per_judul,
               c.jumlah_judul * c.harga_per_judul AS total,
               k.kode AS kloter_kode, k.nama AS kloter_nama
        FROM catatan c LEFT JOIN kloter k ON k.id = c.kloter_id
        WHERE {" AND ".join(conditions)}
        ORDER BY c.tanggal DESC, c.id DESC
    """, query_params)


def get_detail_kloter(kloter_id, periode="harian", tanggal=None, bulan=None, tahun=None):
    where_sql, params = build_filter(periode, tanggal, bulan, tahun, "c")
    conditions = ["c.kloter_id = %s"]
    query_params = [kloter_id, *params]
    if where_sql:
        conditions.append(where_sql.replace("WHERE ", "", 1))
    return fetch_all(f"""
        SELECT c.tanggal, c.jumlah_judul, c.harga_per_judul,
               c.jumlah_judul * c.harga_per_judul AS total,
               j.kode AS joki_kode, j.nama AS joki_nama
        FROM catatan c LEFT JOIN joki j ON j.id = c.joki_id
        WHERE {" AND ".join(conditions)}
        ORDER BY c.tanggal DESC, c.id DESC
    """, query_params)
