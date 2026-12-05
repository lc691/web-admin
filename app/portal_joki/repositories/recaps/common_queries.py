from typing import Optional

from app.core.database import get_clean_dict_cursor


VALID_PERIODS = {"harian", "bulanan", "tahunan"}


def validate_period(periode: str) -> str:
    if periode not in VALID_PERIODS:
        raise ValueError("Periode harus salah satu dari: harian, bulanan, tahunan")
    return periode


def build_filter(
    periode: str = "harian",
    tanggal: Optional[str] = None,
    bulan: Optional[int] = None,
    tahun: Optional[int] = None,
    alias: str = "c",
):
    """Return WHERE clause and parameters; alias is an internal SQL identifier."""
    validate_period(periode)
    where, params = [], []

    if periode == "harian" and tanggal:
        where.append(f"{alias}.tanggal = %s")
        params.append(tanggal)
    elif periode == "bulanan":
        if tahun is not None:
            where.append(f"EXTRACT(YEAR FROM {alias}.tanggal) = %s")
            params.append(tahun)
        if bulan is not None:
            if not 1 <= int(bulan) <= 12:
                raise ValueError("Bulan harus antara 1 sampai 12")
            where.append(f"EXTRACT(MONTH FROM {alias}.tanggal) = %s")
            params.append(bulan)
    elif periode == "tahunan" and tahun is not None:
        where.append(f"EXTRACT(YEAR FROM {alias}.tanggal) = %s")
        params.append(tahun)

    return ("WHERE " + " AND ".join(where), params) if where else ("", params)


def fetch_one(sql: str, params=None):
    with get_clean_dict_cursor() as cur:
        cur.execute(sql, params or [])
        return cur.fetchone()


def fetch_all(sql: str, params=None):
    with get_clean_dict_cursor() as cur:
        cur.execute(sql, params or [])
        return cur.fetchall()


def build_join_filter(periode, tanggal=None, bulan=None, tahun=None, alias="c"):
    """Build date conditions for LEFT JOIN ... ON, preserving zero-activity master rows."""
    where_sql, params = build_filter(periode, tanggal, bulan, tahun, alias)
    return where_sql.replace("WHERE ", "AND ", 1) if where_sql else "", params
