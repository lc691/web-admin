"""
Artists Index Presenter
=======================

Presenter untuk halaman index Artists.
"""

from __future__ import annotations

from .filters import build_filters
from .statistics import build_statistics


# ==========================================================
# INDEX
# ==========================================================

def build_index(
    cursor,
) -> dict:
    """
    Build context untuk halaman Artists.
    """

    context = build_filters(
        cursor,
    )

    context["statistics"] = build_statistics()

    return context
