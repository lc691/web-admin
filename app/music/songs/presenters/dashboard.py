"""
Songs Dashboard Presenter
=========================

Presenter untuk halaman Dashboard Songs.
"""

from __future__ import annotations

from .statistics import build_statistics


# ==========================================================
# DASHBOARD
# ==========================================================

def build_dashboard() -> dict:
    """
    Build dashboard context.
    """

    return {
        "statistics": build_statistics(),
    }
