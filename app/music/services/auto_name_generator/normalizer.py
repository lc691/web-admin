from __future__ import annotations
import re
import unicodedata


def normalize_name(value: str | None) -> str:
    value = unicodedata.normalize("NFKC", value or "")
    return re.sub(r"\s+", " ", value).strip().casefold()
