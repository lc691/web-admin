"""Small presentation helpers shared by assignment pages."""
STATUS_LABELS = {0: "Pending", 1: "Upload", 2: "Revisi", 3: "Selesai"}
STATUS_COLORS = {0: "warning", 1: "info", 2: "danger", 3: "success"}


def status_label(status) -> str:
    try:
        return STATUS_LABELS.get(int(status), "Tidak diketahui")
    except (TypeError, ValueError):
        return "Tidak diketahui"


def status_color(status) -> str:
    try:
        return STATUS_COLORS.get(int(status), "secondary")
    except (TypeError, ValueError):
        return "secondary"
