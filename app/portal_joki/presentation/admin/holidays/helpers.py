"""Shared helpers for holiday routes."""

from datetime import datetime
from typing import Any


def get_month_name(month: int) -> str:
    """Return Indonesian month name."""
    months = [
        "Januari", "Februari", "Maret", "April", "Mei", "Juni",
        "Juli", "Agustus", "September", "Oktober", "November", "Desember",
    ]
    return months[month - 1] if 1 <= month <= 12 else ""


def extract_rows(data: Any) -> list:
    """Normalize service payloads that may be a list or {'data': [...]} ."""
    if isinstance(data, dict):
        rows = data.get("data", [])
        return rows if isinstance(rows, list) else []
    return data if isinstance(data, list) else []


def parse_iso_date(value: str):
    """Parse a YYYY-MM-DD date; raises ValueError for invalid input."""
    return datetime.strptime(value, "%Y-%m-%d").date()
