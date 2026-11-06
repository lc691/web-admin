from __future__ import annotations

import re
from datetime import date
from urllib.parse import urlparse

from app.music.repositories.importer.types import (
    ImportMode,
    ParsedResult,
    ParsedSong,
)


class ParseService:
    """
    Parse imported text.

    Supported formats:

    2 kolom:
      title | release_date

    3 kolom:
      title | artist | status

    4 kolom:
      title | artist | status | release_date
      title | artist | status | youtube_url

    5 kolom:
      title | artist | status | release_date | youtube_url

    Markdown table:
      title | artist | release_date | status | youtube_url

    Supported delimiters:
      TAB, comma, pipe
    """

    DELIMITERS = ("\t", ",", "|")

    YOUTUBE_HOSTS = {
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "music.youtube.com",
        "youtu.be",
        "www.youtu.be",
    }

    MARKDOWN_HEADERS = {
        "title",
        "artist",
        "release date",
        "status",
        "youtube url",
    }

    # ==================================================
    # YOUTUBE URL
    # ==================================================

    @classmethod
    def _is_youtube_url(cls, value: str) -> bool:
        value = value.strip()

        if not value:
            return False

        if value.startswith("//"):
            value = "https:" + value
        elif "://" not in value:
            value = "https://" + value

        try:
            parsed = urlparse(value)
            hostname = (parsed.hostname or "").lower()

            return hostname in cls.YOUTUBE_HOSTS

        except (ValueError, TypeError):
            return False

    @staticmethod
    def _clean_youtube_url(value: str) -> str | None:
        value = value.strip()

        if not value:
            return None

        # Markdown:
        # [https://youtube.com/watch?v=xxx](https://youtube.com/watch?v=xxx)
        match = re.fullmatch(
            r"\[.*?\]\((https?://[^)]+)\)",
            value,
        )

        if match:
            value = match.group(1).strip()

        return value or None

    # ==================================================
    # RELEASE DATE
    # ==================================================

    @staticmethod
    def _parse_release_date(value: str, row: int):
        value = value.strip()

        if not value:
            return None

        try:
            return date.fromisoformat(value)

        except ValueError as exc:
            raise ValueError(
                f"Baris {row}: Tanggal rilis harus menggunakan format YYYY-MM-DD."
            ) from exc

    # ==================================================
    # MARKDOWN TABLE
    # ==================================================

    @classmethod
    def _parse_markdown_row(
        cls,
        line: str,
        row: int,
    ) -> ParsedSong | None:

        if not line.startswith("|"):
            return None

        parts = [
            part.strip()
            for part in line.strip().strip("|").split("|")
        ]

        # Abaikan separator Markdown:
        # | -------- | -------- |
        if all(
            re.fullmatch(r":?-{3,}:?", part.replace(" ", ""))
            for part in parts
        ):
            return None

        # Abaikan header tabel Markdown.
        normalized = {
            part.casefold()
            for part in parts
        }

        if normalized == cls.MARKDOWN_HEADERS:
            return None

        if len(parts) != 5:
            raise ValueError(
                f"Baris {row}: Format Markdown harus memiliki 5 kolom "
                "(Title, Artist, Release Date, Status, YouTube URL)."
            )

        title, artist, release_date_raw, status, youtube_url = parts

        if not title:
            raise ValueError(f"Baris {row}: Title tidak boleh kosong.")

        if not artist:
            raise ValueError(f"Baris {row}: Artist tidak boleh kosong.")

        clean_url = cls._clean_youtube_url(youtube_url)

        if clean_url and not cls._is_youtube_url(clean_url):
            raise ValueError(
                f"Baris {row}: URL YouTube tidak valid."
            )

        return ParsedSong(
            title=title,
            artist=artist,
            status=status.casefold().replace(" ", "_"),
            release_date=cls._parse_release_date(
                release_date_raw,
                row,
            ),
            youtube_url=clean_url,
        )

    # ==================================================
    # NORMAL TEXT PARSER
    # ==================================================

    @classmethod
    def _split_line(
        cls,
        line: str,
        row: int,
    ) -> list[str]:

        for delimiter in cls.DELIMITERS:
            parts = [
                part.strip()
                for part in line.split(delimiter)
            ]

            if len(parts) in (2, 3, 4, 5):
                return parts

        raise ValueError(
            f"Baris {row}: Format tidak valid. "
            "Gunakan 2, 3, 4, atau 5 kolom."
        )

    # ==================================================
    # MAIN PARSER
    # ==================================================

    @classmethod
    def text(cls, content: str) -> ParsedResult:

        songs: list[ParsedSong] = []
        mode: ImportMode | None = None

        for row, line in enumerate(
            content.splitlines(),
            start=1,
        ):

            line = line.strip()

            if not line:
                continue

            # ==========================================
            # MARKDOWN TABLE
            # ==========================================

            markdown_song = cls._parse_markdown_row(
                line,
                row,
            )

            # Baris Markdown yang dikenali sebagai header atau separator
            # tidak boleh diteruskan ke parser teks biasa.
            if line.startswith("|") and markdown_song is None:
                continue

            if markdown_song is not None:

                if mode is None:
                    mode = ImportMode.FULL

                elif mode != ImportMode.FULL:
                    raise ValueError(
                        f"Baris {row}: Jumlah/jenis kolom tidak konsisten."
                    )

                songs.append(markdown_song)
                continue

            # ==========================================
            # NORMAL TEXT
            # ==========================================

            parts = cls._split_line(line, row)

            row_mode = (
                ImportMode.RELEASE_DATE
                if len(parts) == 2
                else ImportMode.NORMAL
                if len(parts) == 3
                else ImportMode.FULL
            )

            if mode is None:
                mode = row_mode

            elif row_mode != mode:
                raise ValueError(
                    f"Baris {row}: Jumlah/jenis kolom tidak konsisten."
                )

            # ==========================================
            # RELEASE DATE UPDATE
            # ==========================================

            if len(parts) == 2:

                title, release_date_raw = parts

                songs.append(
                    ParsedSong(
                        title=title,
                        release_date=cls._parse_release_date(
                            release_date_raw,
                            row,
                        ),
                    )
                )

                continue

            # ==========================================
            # NORMAL / FULL IMPORT
            # ==========================================

            title, artist, status = parts[:3]

            release_date = None
            youtube_url = None

            if len(parts) == 4:

                fourth = parts[3]

                if cls._is_youtube_url(fourth):
                    youtube_url = cls._clean_youtube_url(
                        fourth
                    )

                else:
                    release_date = cls._parse_release_date(
                        fourth,
                        row,
                    )

            elif len(parts) == 5:

                release_date = cls._parse_release_date(
                    parts[3],
                    row,
                )

                youtube_url = cls._clean_youtube_url(
                    parts[4]
                )

                if youtube_url and not cls._is_youtube_url(
                    youtube_url
                ):
                    raise ValueError(
                        f"Baris {row}: URL YouTube tidak valid."
                    )

            songs.append(
                ParsedSong(
                    title=title,
                    artist=artist,
                    status=status.casefold().replace(" ", "_"),
                    release_date=release_date,
                    youtube_url=youtube_url,
                )
            )

        return ParsedResult(
            mode=mode or ImportMode.NORMAL,
            songs=songs,
        )
