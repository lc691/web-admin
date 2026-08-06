"""
Artists Presenter Constants
===========================

Konstanta yang digunakan oleh seluruh presenter Artists.
"""

from __future__ import annotations

from typing import Final

# ==========================================================
# STATUS OPTIONS
# ==========================================================

STATUS_OPTIONS: Final[list[dict[str, str]]] = [
    {"value": "review", "label": "Review"},
    {"value": "approved", "label": "Approved"},
    {"value": "live", "label": "Live"},
    {"value": "take_down", "label": "Take Down"},
    {"value": "topic", "label": "Topic"},
    {"value": "no_ads", "label": "No Ads"},
]

# ==========================================================
# STATISTICS CARDS
# ==========================================================

STATISTIC_CARDS = [
    {
        "key": "total",
        "label": "Total Artists",
        "color": "primary",
        "icon": "fa-microphone",
    },
    {
        "key": "with_songs",
        "label": "With Songs",
        "color": "success",
        "icon": "fa-music",
    },
    {
        "key": "without_songs",
        "label": "Without Songs",
        "color": "warning",
        "icon": "fa-user-slash",
    },
    {
        "key": "total_songs",
        "label": "Total Songs",
        "color": "info",
        "icon": "fa-compact-disc",
    },
    {
        "key": "average_songs",
        "label": "Average Songs",
        "color": "secondary",
        "icon": "fa-chart-line",
    },
]

# ==========================================================
# STATUS STYLES
# ==========================================================

STATUS_STYLES: Final[dict[str, dict[str, str]]] = {
    "Review": {
        "color": "warning",
        "icon": "fa-clock",
        "badge": "bg-warning text-dark",
    },
    "Approved": {
        "color": "info",
        "icon": "fa-check-circle",
        "badge": "bg-info text-white",
    },
    "Live": {
        "color": "success",
        "icon": "fa-play-circle",
        "badge": "bg-success text-white",
    },
    "Take Down": {
        "color": "danger",
        "icon": "fa-ban",
        "badge": "bg-danger text-white",
    },
    "Topic": {
        "color": "secondary",
        "icon": "fa-tags",
        "badge": "bg-secondary text-white",
    },
    "No Ads": {
        "color": "dark",
        "icon": "fa-ad",
        "badge": "bg-dark text-white",
    },
}
