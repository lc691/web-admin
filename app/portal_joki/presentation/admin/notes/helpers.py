from datetime import datetime
from fastapi import HTTPException

def validate_tanggal(tanggal: str) -> str:
    try:
        datetime.strptime(tanggal, "%Y-%m-%d")
        return tanggal
    except (TypeError, ValueError):
        raise HTTPException(400, "Format tanggal harus YYYY-MM-DD")
