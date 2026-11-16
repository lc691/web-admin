"""
Export Song Selector
====================

Business logic untuk memilih lagu export.
"""

from __future__ import annotations

from collections import defaultdict

from app.music.repositories.export.types import SongRow


def calculate_target(allocations: list[dict]) -> int:
    """Hitung total lagu dari alokasi seluruh joki."""
    target = sum(int(item["jumlah_lagu"]) for item in allocations)

    if target < 1:
        raise ValueError("Isi jumlah lagu minimal satu joki.")

    return target


def group_by_channel(songs: list[SongRow]) -> dict[int, list[SongRow]]:
    grouped: dict[int, list[SongRow]] = defaultdict(list)
    for song in songs:
        grouped[song["channel_id"]].append(song)
    return dict(grouped)


def select_round_robin(
    grouped: dict[int, list[SongRow]],
    *,
    target: int,
    preferred_channel_limit: int,
) -> list[SongRow]:
    selected: list[SongRow] = []
    channel_counts = {channel_id: 0 for channel_id in grouped}

    while len(selected) < target:
        added = False
        for channel_id, channel_songs in grouped.items():
            if len(selected) >= target:
                break
            if channel_counts[channel_id] >= preferred_channel_limit:
                continue
            if not channel_songs:
                continue
            selected.append(channel_songs.pop(0))
            channel_counts[channel_id] += 1
            added = True
        if not added:
            break

    return selected


def fill_remaining(
    grouped: dict[int, list[SongRow]],
    selected: list[SongRow],
    *,
    target: int,
) -> list[SongRow]:
    if len(selected) >= target:
        return selected

    while len(selected) < target:
        added = False
        for channel_songs in grouped.values():
            if len(selected) >= target:
                break
            if channel_songs:
                selected.append(channel_songs.pop(0))
                added = True
        if not added:
            break

    return selected


def select_songs(
    songs: list[SongRow],
    *,
    target: int,
    preferred_channel_limit: int,
) -> list[SongRow]:
    if target < 1:
        raise ValueError("Target lagu harus lebih besar dari 0.")

    grouped = group_by_channel(songs)
    selected = select_round_robin(
        grouped,
        target=target,
        preferred_channel_limit=preferred_channel_limit,
    )
    return fill_remaining(grouped, selected, target=target)
