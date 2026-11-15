"""
Export Song Selector
====================

Business logic untuk memilih lagu export.

Algorithm:
1. Group by channel
2. Preferred Channel Limit (Round Robin)
3. Adaptive Fill
4. Target otomatis berdasarkan label terpilih
"""

from __future__ import annotations

from collections import defaultdict

from app.music.repositories.export.types import SongRow


# ==========================================================
# GROUP LABEL CONFIGURATION
# ==========================================================

LABEL_GROUPS: dict[str, int] = {
    "MCL": 4,
    "FKR": 4,
    "RHN": 4,
    "SPX": 4,
    "BPA": 4,
    "ZAM": 2,
    "XYZ": 4,
    "IKY": 4,

}

SONGS_PER_GROUP = 10


# ==========================================================
# CALCULATE TARGET
# ==========================================================


def calculate_target(
    selected_labels: list[str],
) -> int:
    """
    Hitung target lagu unik berdasarkan label terpilih.

    Contoh:
        MCL             -> 40
        MCL + FKR       -> 80
        MCL + FKR + RHN -> 120
        Semua label     -> 260
    """

    labels = set(selected_labels)

    if not labels:
        raise ValueError(
            "Pilih minimal satu label untuk export."
        )

    unknown_labels = labels - LABEL_GROUPS.keys()

    if unknown_labels:
        raise ValueError(
            f"Label tidak dikenal: {sorted(unknown_labels)}"
        )

    return sum(
        LABEL_GROUPS[label] * SONGS_PER_GROUP
        for label in labels
    )


# ==========================================================
# GROUP BY CHANNEL
# ==========================================================


def group_by_channel(
    songs: list[SongRow],
) -> dict[int, list[SongRow]]:
    """
    Group songs by channel.
    """

    grouped: dict[int, list[SongRow]] = defaultdict(list)

    for song in songs:
        grouped[song["channel_id"]].append(song)

    return dict(grouped)


# ==========================================================
# ROUND ROBIN
# ==========================================================


def select_round_robin(
    grouped: dict[int, list[SongRow]],
    *,
    target: int,
    preferred_channel_limit: int,
) -> list[SongRow]:
    """
    Distribute songs fairly across channels.

    Each channel may contribute up to
    preferred_channel_limit songs in phase 1.
    """

    selected: list[SongRow] = []

    channel_counts = {
        channel_id: 0
        for channel_id in grouped
    }

    while len(selected) < target:
        added = False

        for channel_id, songs in grouped.items():
            if len(selected) >= target:
                break

            if channel_counts[channel_id] >= preferred_channel_limit:
                continue

            if not songs:
                continue

            selected.append(songs.pop(0))
            channel_counts[channel_id] += 1
            added = True

        if not added:
            break

    return selected


# ==========================================================
# FILL REMAINING
# ==========================================================


def fill_remaining(
    grouped: dict[int, list[SongRow]],
    selected: list[SongRow],
    *,
    target: int,
) -> list[SongRow]:
    """
    Ignore preferred channel limit and fill remaining target.
    """

    if len(selected) >= target:
        return selected

    while len(selected) < target:
        added = False

        for songs in grouped.values():
            if len(selected) >= target:
                break

            if not songs:
                continue

            selected.append(songs.pop(0))
            added = True

        if not added:
            break

    return selected


# ==========================================================
# SELECT SONGS
# ==========================================================


def select_songs(
    songs: list[SongRow],
    *,
    target: int,
    preferred_channel_limit: int,
) -> list[SongRow]:
    """
    Select songs using Round Robin and Adaptive Fill.

    Target is supplied by calculate_target() after
    accounting for duplicate settings in the service.
    """

    if target < 1:
        raise ValueError("Target lagu harus lebih besar dari 0.")

    grouped = group_by_channel(songs)

    selected = select_round_robin(
        grouped,
        target=target,
        preferred_channel_limit=preferred_channel_limit,
    )

    return fill_remaining(
        grouped,
        selected,
        target=target,
    )
