"""Orkestrasi seleksi Daily Rotation."""
from .selector import select_round_robin


def build_rotation(
    songs: list[dict],
    cooldown_titles: set[str],
    target: int | None = None,
    used_song_ids: set[int] | None = None,
) -> list[dict]:
    return select_round_robin(
        songs,
        cooldown_titles,
        target,
        used_song_ids,
    )
