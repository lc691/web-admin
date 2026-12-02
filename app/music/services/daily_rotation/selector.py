"""Seleksi round-robin lintas channel."""
from __future__ import annotations
from collections import defaultdict, deque
from .cooldown import normalize_title


def select_round_robin(
    songs: list[dict],
    active_cooldowns: set[str],
    target: int | None = None,
) -> list[dict]:
    """Pilih satu lagu per channel setiap putaran.

    Judul yang masih cooldown diblokir secara global lintas channel dan ID.
    Jika suatu channel habis, channel lain tetap diproses pada putaran berikutnya.
    target=None berarti ambil semua kandidat eligible yang tersedia.
    """
    grouped: dict[int, deque] = defaultdict(deque)
    seen_titles: set[str] = set()

    for original in songs:
        song = dict(original)
        normalized = normalize_title(song.get("title"))
        if not normalized or normalized in active_cooldowns or normalized in seen_titles:
            continue
        song["title_normalized"] = normalized
        grouped[int(song["channel_id"])].append(song)
        # Judul yang sama dalam stok saat ini hanya boleh terpilih satu kali.
        seen_titles.add(normalized)

    channel_ids = sorted(grouped)
    selected: list[dict] = []
    while channel_ids and (target is None or len(selected) < target):
        next_round: list[int] = []
        for channel_id in channel_ids:
            queue = grouped[channel_id]
            if queue and (target is None or len(selected) < target):
                selected.append(queue.popleft())
            if queue:
                next_round.append(channel_id)
        channel_ids = next_round
    return selected
