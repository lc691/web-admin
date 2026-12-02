"""Normalisasi judul dan aturan cooldown global."""
from __future__ import annotations
import unicodedata

COOLDOWN_HOURS = 72


def normalize_title(title: str | None) -> str:
    """Normalisasi konservatif: NFKC, casefold, dan spasi dirapikan.

    Tanda baca dipertahankan agar dua judul yang memang berbeda tidak
    otomatis dianggap sama.
    """
    value = unicodedata.normalize("NFKC", title or "")
    return " ".join(value.casefold().split())
