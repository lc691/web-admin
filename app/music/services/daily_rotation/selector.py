"""Seleksi round-robin dengan prioritas stok yang belum pernah digunakan."""
from __future__ import annotations

from collections import defaultdict, deque

from .cooldown import normalize_title


def _round_robin(
    grouped: dict[int, deque],
    target: int | None,
) -> list[dict]:
    """Ambil satu lagu per channel setiap putaran."""
    channel_ids = sorted(grouped)
    selected: list[dict] = []

    while channel_ids and (target is None or len(selected) < target):
        next_round = []

        for channel_id in channel_ids:
            queue = grouped[channel_id]

            if queue and (target is None or len(selected) < target):
                selected.append(queue.popleft())

            if queue:
                next_round.append(channel_id)

        channel_ids = next_round

    return selected


def select_round_robin(
    songs: list[dict],
    active_cooldowns: set[str],
    target: int | None = None,
    used_song_ids: set[int] | None = None,
) -> list[dict]:
    """
    Prioritaskan lagu yang belum pernah digunakan.

    Lagu lama hanya digunakan jika stok baru tidak mencukupi.
    Cooldown judul global 72 jam tetap berlaku.
    """
    used_song_ids = used_song_ids or set()

    candidates: dict[str, dict] = {}

    for original in songs:
        song = dict(original)
        normalized = normalize_title(song.get("title"))

        if not normalized or normalized in active_cooldowns:
            continue

        song_id = int(song["id"])
        song["title_normalized"] = normalized

        existing = candidates.get(normalized)

        # Jika judul sama ditemukan, prioritaskan ID yang belum digunakan.
        if existing is None:
            candidates[normalized] = song
        elif (
            int(existing["id"]) in used_song_ids
            and song_id not in used_song_ids
        ):
            candidates[normalized] = song

    fresh_grouped: dict[int, deque] = defaultdict(deque)
    used_grouped: dict[int, deque] = defaultdict(deque)

    for song in candidates.values():
        channel_id = int(song["channel_id"])

        if int(song["id"]) in used_song_ids:
            used_grouped[channel_id].append(song)
        else:
            fresh_grouped[channel_id].append(song)

    # Prioritas pertama: lagu yang belum pernah digunakan.
    selected = _round_robin(fresh_grouped, target)

    # Prioritas kedua: lagu lama jika stok baru tidak mencukupi.
    if target is None or len(selected) < target:
        remaining = None if target is None else target - len(selected)
        selected.extend(_round_robin(used_grouped, remaining))

    return selected
