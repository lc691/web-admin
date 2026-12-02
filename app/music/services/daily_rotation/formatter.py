"""Formatter TXT Daily Rotation."""
from __future__ import annotations


def build_txt(songs: list[dict]) -> str:
    lines: list[str] = []

    for index, song in enumerate(songs, start=1):
        title = (song.get("title") or "").strip()
        artist = (song.get("artist") or "").strip()
        youtube_url = (song.get("youtube_url") or "").strip()

        label = " ".join(
            part for part in (title, artist) if part
        )

        lines.append(
            f"{index}. {label}\n{youtube_url}"
        )

    return "\n\n".join(lines)
