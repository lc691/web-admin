"""
Songs Presenter Constants
=========================

Konstanta untuk Presenter Songs.
"""

from __future__ import annotations

from typing import Final

# ==========================================================
# STATUS OPTIONS
# ==========================================================

STATUS_OPTIONS = [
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

STATISTIC_CARDS: Final[list[dict]] = [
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
# STATUS LABELS
# ==========================================================

STATUS_LABELS: Final[dict[str, str]] = {
    "Review": "Review",
    "Approved": "Approved",
    "Live": "Live",
    "Take Down": "Take Down",
    "Topic": "Topic",
    "No Ads": "No Ads",
}

# ==========================================================
# STATUS COLORS
# ==========================================================

STATUS_COLORS: Final[dict[str, str]] = {
    "Review": "warning",
    "Approved": "info",
    "Live": "success",
    "Take Down": "danger",
    "Topic": "secondary",
    "No Ads": "dark",
}

# ==========================================================
# STATUS BADGES
# ==========================================================

STATUS_BADGES: Final[dict[str, str]] = {
    "Review": "bg-warning text-dark",
    "Approved": "bg-info text-white",
    "Live": "bg-success text-white",
    "Take Down": "bg-danger text-white",
    "Topic": "bg-secondary text-white",
    "No Ads": "bg-dark text-white",
}

# ==========================================================
# STATUS ICONS
# ==========================================================

STATUS_ICONS: Final[dict[str, str]] = {
    "Review": "fa-clock",
    "Approved": "fa-check-circle",
    "Live": "fa-play-circle",
    "Take Down": "fa-ban",
    "Topic": "fa-tags",
    "No Ads": "fa-ad",
}

# ==========================================================
# STATUS VALUES
# ==========================================================

STATUS_VALUES: Final[dict[str, str]] = {
    "review": "Review",
    "approved": "Approved",
    "live": "Live",
    "take_down": "Take Down",
    "topic": "Topic",
    "no_ads": "No Ads",
}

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
