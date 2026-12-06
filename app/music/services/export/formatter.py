"""
Export Formatter
================

Membangun TXT export berdasarkan alokasi lagu per joki.
"""

from __future__ import annotations

from urllib.parse import quote_plus

from app.music.repositories.export.types import SongRow
from .youtube import build_song_youtube_url


SONGS_PER_GROUP = 10


def build_song_line(number: int, song: SongRow) -> str:
    title = (song.get("title") or "").strip().lower()
    artist = (song.get("artist") or "").strip().lower()
    youtube_url = build_song_youtube_url(song)
    return f"{number}. 🇺🇲 Judul: {title} {artist}\n{youtube_url}"


# def build_allocation_groups(allocations: list[dict]) -> list[tuple[str, int]]:
#     """Bentuk grup per joki; grup terakhir boleh berisi kurang dari 10 lagu."""
#     groups = []
#     for allocation in allocations:
#         kode = allocation["kode"]
#         remaining = int(allocation["jumlah_lagu"])
#         group_number = 1
#         while remaining > 0:
#             count = min(SONGS_PER_GROUP, remaining)
#             groups.append((f"{kode} {group_number}", count))
#             remaining -= count
#             group_number += 1
#     return groups

import random


def build_allocation_groups(
    allocations: list[dict],
) -> list[tuple[str, int]]:
    """
    Membentuk grup absen berdasarkan alokasi joki.

    - Urutan joki diacak setiap generate.
    - Kelompok setiap joki tetap berurutan.
    - Maksimal 10 lagu per kelompok.
    - Kelompok terakhir boleh kurang dari 10 lagu.
    """
    groups = []

    shuffled_allocations = list(allocations)
    random.shuffle(shuffled_allocations)

    for allocation in shuffled_allocations:
        kode = allocation["kode"]
        remaining = int(allocation["jumlah_lagu"])
        group_number = 1

        while remaining > 0:
            count = min(SONGS_PER_GROUP, remaining)

            groups.append((
                f"{kode} {group_number}",
                count,
            ))

            remaining -= count
            group_number += 1

    return groups


def build_txt(
    songs: list[SongRow],
    *,
    allocations: list[dict],
) -> str:
    if not songs:
        return ""

    groups = build_allocation_groups(allocations)
    expected_capacity = sum(count for _, count in groups)

    if len(songs) != expected_capacity:
        raise ValueError(
            f"Jumlah lagu hasil export ({len(songs)}) tidak sesuai "
            f"total alokasi joki ({expected_capacity})."
        )

    lines = []
    song_index = 0

    for group_name, group_count in groups:
        for number in range(1, group_count + 1):
            song = songs[song_index]
            song_index += 1
            lines.append(build_song_line(number, song))

        lines.append(
            f"NAMA ABSEN : {group_name}\n"
            "================="
        )

    return "\n\n".join(lines)


def build_testing_txt(songs) -> str:
    """TXT testing global, read-only, tanpa pengelompokan dan duplikasi."""
    lines = []
    seen_ids = set()

    for song in songs:
        song_id = song.get("id", song.get("song_id"))
        if song_id is not None:
            if song_id in seen_ids:
                continue
            seen_ids.add(song_id)

        title = (song.get("title") or "").strip().lower()
        artist = (song.get("artist") or song.get("artist_name") or "").strip().lower()
        if not title:
            continue

        youtube_url = (
            "https://www.youtube.com/results?search_query="
            f"{quote_plus(f'{title} {artist}')}"
        )
        lines.append(
            f"{len(lines) + 1}. 🇺🇲 Judul: {title} {artist}\n{youtube_url}"
        )

    return "\n\n".join(lines)
