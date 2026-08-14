"""
Songs Presenter Constants
=========================

Konstanta yang digunakan oleh seluruh presenter Songs.
"""

from __future__ import annotations

from typing import Final

# ==========================================================
# STATUS OPTIONS
# ==========================================================

STATUS_OPTIONS: Final[list[dict[str, str]]] = [
    {"value": "draft", "label": "Draft"},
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

STATISTIC_CARDS: Final[list[dict[str, str]]] = [
    {
        "key": "total",
        "label": "Total Songs",
        "color": "primary",
        "icon": "fa-music",
    },
    {
        "key": "live",
        "label": "Live",
        "color": "success",
        "icon": "fa-play-circle",
    },
    {
        "key": "draft",
        "label": "Draft",
        "color": "secondary",
        "icon": "fa-play-circle",
    },
    {
        "key": "review",
        "label": "Review",
        "color": "warning",
        "icon": "fa-clock",
    },
    {
        "key": "approved",
        "label": "Approved",
        "color": "info",
        "icon": "fa-check-circle",
    },
    {
        "key": "take_down",
        "label": "Take Down",
        "color": "danger",
        "icon": "fa-ban",
    },
    {
        "key": "topic",
        "label": "Topic",
        "color": "secondary",
        "icon": "fa-tags",
    },
    {
        "key": "no_ads",
        "label": "No Ads",
        "color": "dark",
        "icon": "fa-ad",
    },
]

# ==========================================================
# STATUS STYLES
# ==========================================================

STATUS_STYLES: Final[dict[str, dict[str, str]]] = {
    "Draft": {
        "color": "secondary",
        "icon": "fa-clock",
        "badge": "bg-secondary text-dark",
    },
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
