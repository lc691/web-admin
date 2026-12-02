"""Shared helpers for Admin Review routes."""

def get_review_status_label(status: int) -> str:
    """Return the human-readable review status."""
    status_map = {1: "Approved", 2: "Revisi", 3: "Rejected"}
    return status_map.get(status, "Unknown")


def get_review_status_color(status: int) -> str:
    """Return the UI color for a review status."""
    color_map = {1: "success", 2: "warning", 3: "danger"}
    return color_map.get(status, "secondary")


def enrich_review_status(items):
    """Add display labels/colors to mutable review rows."""
    for item in items:
        item["status_label"] = get_review_status_label(item.get("status", 0))
        item["status_color"] = get_review_status_color(item.get("status", 0))
    return items
