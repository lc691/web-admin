"""
Export Formatter
================

Build TXT export output berdasarkan label yang dipilih.
"""

from __future__ import annotations

from app.music.repositories.export.types import SongRow
from urllib.parse import quote_plus

from .labels import GROUP_LABELS
from .selector import LABEL_GROUPS
from .youtube import build_song_youtube_url


# ==========================================================
# SONG LINE
# ==========================================================


def build_song_line(
    number: int,
    song: SongRow,
) -> str:
    """
    Build one song entry.
    """

    title = song["title"].strip().lower()
    artist = song["artist"].strip().lower()

    youtube_url = build_song_youtube_url(song)

    return (
        f"{number}. 🇺🇲 Judul: {title} {artist}\n"
        f"{youtube_url}"
    )


# ==========================================================
# BUILD SELECTED GROUPS
# ==========================================================


def build_selected_groups(
    selected_labels: list[str],
) -> list[tuple[int, str]]:
    """
    Return (global_group_number, label) pairs
    in the order defined by LABEL_GROUPS.

    Example:
        ["FKR"] -> [(5, "FKR 1"), ..., (8, "FKR 4")]
    """

    selected = set(selected_labels)
    groups: list[tuple[int, str]] = []

    global_group = 1

    for label, group_count in LABEL_GROUPS.items():
        for local_group in range(1, group_count + 1):
            if label in selected:
                group_name = f"{label} {local_group}"

                # Keep the global numbering aligned with labels.py.
                groups.append((global_group, group_name))

            global_group += 1

    return groups


# ==========================================================
# EXPORT TEXT
# ==========================================================


def build_txt(
    songs: list[SongRow],
    *,
    selected_labels: list[str],
    group_size: int = 10,
) -> str:
    """
    Build TXT export with selected labels only.

    Songs are distributed sequentially into the selected groups.
    Each group contains up to group_size songs.
    """

    if not songs:
        return ""

    groups = build_selected_groups(selected_labels)

    expected_capacity = len(groups) * group_size

    if len(songs) > expected_capacity:
        raise ValueError(
            f"Jumlah lagu ({len(songs)}) melebihi kapasitas "
            f"label terpilih ({expected_capacity})."
        )

    lines: list[str] = []

    for index, song in enumerate(songs, start=1):
        group_index = (index - 1) // group_size
        number = ((index - 1) % group_size) + 1

        lines.append(
            build_song_line(
                number,
                song,
            )
        )

        is_group_end = (
            index % group_size == 0
            or index == len(songs)
        )

        if is_group_end:
            if group_index >= len(groups):
                raise ValueError(
                    "Grup label tidak tersedia untuk lagu ini."
                )

            _, group_name = groups[group_index]

            lines.append(
                f"NAMA ABSEN : {group_name}\n"
                "================="
            )

    return "\n\n".join(lines)


def build_testing_txt(songs) -> str:
    """
    Membuat TXT testing global:
    - Tidak dikelompokkan berdasarkan label.
    - Tidak ada duplikasi berdasarkan ID lagu.
    - Penomoran berurutan dari 1 sampai selesai.
    """
    lines = []
    seen_ids = set()

    for song in songs:
        song_id = song.get("id", song.get("song_id"))

        # Jaga-jaga jika batch berisi ID lagu yang berulang.
        if song_id is not None:
            if song_id in seen_ids:
                continue
            seen_ids.add(song_id)

        title = (song.get("title") or "").strip().lower()
        artist = (
            song.get("artist")
            or song.get("artist_name")
            or ""
        ).strip().lower()

        if not title:
            continue

        query = quote_plus(f"{title} {artist}")
        youtube_url = (
            "https://www.youtube.com/results?search_query="
            f"{query}"
        )

        number = len(lines) + 1

        lines.append(
            f"{number}. 🇺🇲 Judul: {title} {artist}\n"
            f"{youtube_url}"
        )

    return "\n\n".join(lines)
