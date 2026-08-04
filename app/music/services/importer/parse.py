from __future__ import annotations

from app.music.repositories.songs.types import SongStatus

from .types import ParsedSong


class ParseService:
    @staticmethod
    def text(content: str) -> list[ParsedSong]:
        songs: list[ParsedSong] = []

        for line in content.splitlines():
            line = line.strip()

            if not line:
                continue

            parts = line.split("\t")

            if len(parts) == 1:
                parts = line.split(",")

            if len(parts) == 1:
                parts = line.split("|")

            parts = [part.strip() for part in parts if part.strip()]

            if len(parts) != 3:
                raise ValueError(
                    f"Format tidak valid: {line}"
                )

            title, artist, status = parts

            songs.append(
                ParsedSong(
                    title=title,
                    artist=artist,
                    status=status.strip().lower().replace(" ", "_"),
                )
            )

        return songs
