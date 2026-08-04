"""
Songs Table Presenter
=====================

Presenter untuk DataTable Songs.
"""

from __future__ import annotations

from .filters import build_filters


# ==========================================================
# TABLE
# ==========================================================

def build_table(
    cursor,
) -> dict:
    """
    Build table context.
    """

    return build_filters(
        cursor,
    )
