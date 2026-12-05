"""Helper bersama untuk halaman dan aksi penugasan."""

from datetime import datetime
from urllib.parse import quote


STATUS_LABELS = {
    0: "Pending",
    1: "Upload",
    2: "Revisi",
    3: "Selesai",
}

STATUS_COLORS = {
    0: "warning",
    1: "info",
    2: "danger",
    3: "success",
}


def get_status_label(status: int) -> str:
    return STATUS_LABELS.get(status, "Unknown")


def get_status_color(status: int) -> str:
    return STATUS_COLORS.get(status, "secondary")


def parse_date(value: str | None):
    """Parse YYYY-MM-DD. Return None for empty values; raise ValueError if invalid."""
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%d").date()


def redirect_with_message(path: str, key: str, message: str):
    """Build a redirect URL with safely encoded query-string message."""
    from fastapi.responses import RedirectResponse

    return RedirectResponse(
        url=f"{path}?{key}={quote(str(message), safe='')}",
        status_code=303,
    )
