"""
Export Group Labels
===================

Group label untuk formatter export.
"""

from __future__ import annotations

# ==========================================================
# GROUP LABELS
# ==========================================================

GROUP_LABELS: dict[int, str] = {
    1: "MCL 1",
    2: "MCL 2",
    3: "MCL 3",
    4: "MCL 4",
    # 40 LAGU
    5: "FKR 1",
    6: "FKR 2",
    7: "FKR 3",
    8: "FKR 4",
    # 80 LAGU
    9: "RHN 1",
    10: "RHN 2",
    11: "RHN 3",
    12: "RHN 4",
    # 120 LAGU
    13: "SPX 1",
    14: "SPX 2",
    15: "ZAM 1",
    16: "ZAM 2",
    # 160 LAGU
    17: "XYZ 1",
    18: "XYZ 2",
    19: "XYZ 3",
    20: "XYZ 4",
    # 200 LAGU
    21: "IKY 1",
    22: "IKY 2",
    23: "IKY 3",
    24: "IKY 4",
    # 240
    25: "BPA 1",
    26: "BPA 2",
    # 260
}


# ==========================================================
# GROUP LABEL
# ==========================================================


def get_group_label(
    group: int,
) -> str:
    """
    Return group label.

    Unknown groups fall back to
    "GROUP <number>".
    """

    return GROUP_LABELS.get(
        group,
        f"GROUP {group}",
    )


# ==========================================================
# GROUP NUMBER
# ==========================================================


def get_group_number(
    index: int,
    *,
    group_size: int = 10,
) -> int:
    """
    Return group number based on item index.

    Example

        group_size = 10

        1..10   -> 1
        11..20  -> 2
        21..30  -> 3
    """

    return ((index - 1) // group_size) + 1


# ==========================================================
# IS GROUP END
# ==========================================================


def is_group_end(
    index: int,
    *,
    group_size: int = 10,
) -> bool:
    """
    Return True if current index is
    the last item of a group.
    """

    return index % group_size == 0


# ==========================================================
# BUILD GROUP SEPARATOR
# ==========================================================


def build_group_separator(
    group: int,
) -> str:
    """
    Build separator text.

    Example

        NAMA ABSEN : AMR 1
        =================
    """

    label = get_group_label(group)

    return (
        f"NAMA ABSEN : {label}\n"
        "================="
    )
