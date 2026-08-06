"""
Artists Statistics Presenter
============================
"""

from __future__ import annotations

from .constants import STATISTIC_CARDS


# ==========================================================
# STATISTICS
# ==========================================================

def build_statistics() -> list[dict]:
    """
    Build statistics cards.
    """

    return [
        {
            **card,
            "value": 0,
        }
        for card in STATISTIC_CARDS
    ]
