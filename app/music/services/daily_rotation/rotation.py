"""Orkestrasi putaran channel; modul dipisah agar mudah diuji."""
from .selector import select_round_robin


def build_rotation(songs: list[dict], cooldown_titles: set[str], target: int | None = None) -> list[dict]:
    return select_round_robin(songs, cooldown_titles, target)
