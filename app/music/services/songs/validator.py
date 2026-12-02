"""
Songs Validator
===============

Validation helpers untuk feature Songs.

Validator tidak mengakses database dan tidak
mengandung query SQL.
"""

from __future__ import annotations

import re

from app.music.repositories.songs.types import (
    CreateSong,
    SongStatus,
    UpdateSong,
)


class SongValidator:
    """
    Validator untuk Songs.
    """

    MAX_TITLE_LENGTH = 255
    ISRC_PATTERN = re.compile(r"^[A-Z]{2}[A-Z0-9]{3}[0-9]{7}$")

    VALID_STATUSES: tuple[SongStatus, ...] = (
        "draft",
        "review",
        "approved",
        "scheduled",
        "unreleased",
        "released",
        "live",
        "topic",
        "take_down",
        "no_ads",
    )

    # ==========================================================
    # TITLE
    # ==========================================================

    @classmethod
    def title(
        cls,
        title: str,
    ) -> None:
        title = title.strip()

        if not title:
            raise ValueError(
                "Title is required."
            )

        if len(title) > cls.MAX_TITLE_LENGTH:
            raise ValueError(
                f"Title must not exceed {cls.MAX_TITLE_LENGTH} characters."
            )

    # ==========================================================
    # ISRC
    # ==========================================================

    @classmethod
    def normalize_isrc(
        cls,
        isrc: str | None,
    ) -> str | None:
        """Normalize ISRC to 12 uppercase characters without separators."""
        if isrc is None:
            return None

        normalized = str(isrc).strip().upper().replace("-", "").replace(" ", "")
        if not normalized:
            return None

        if not cls.ISRC_PATTERN.fullmatch(normalized):
            raise ValueError(
                "ISRC tidak valid. Format harus 12 karakter, contoh: USABC2612345."
            )

        return normalized

    # ==========================================================
    # ARTIST
    # ==========================================================

    @staticmethod
    def artist_id(
        artist_id: int,
    ) -> None:
        if artist_id <= 0:
            raise ValueError(
                "Invalid artist."
            )

    # ==========================================================
    # STATUS
    # ==========================================================

    @classmethod
    def status(
        cls,
        status: SongStatus,
    ) -> None:
        if status not in cls.VALID_STATUSES:
            raise ValueError(
                f"Invalid status: {status}"
            )

    # ==========================================================
    # SONG ID
    # ==========================================================

    @staticmethod
    def song_id(
        song_id: int,
    ) -> None:
        if song_id <= 0:
            raise ValueError(
                "Invalid song."
            )

    # ==========================================================
    # CREATE
    # ==========================================================

    @classmethod
    def create(
        cls,
        data: CreateSong,
    ) -> None:
        cls.artist_id(
            data["artist_id"],
        )

        cls.title(
            data["title"],
        )

        cls.status(
            data["status"],
        )

        cls.normalize_isrc(data.get("isrc"))

    # ==========================================================
    # UPDATE
    # ==========================================================

    @classmethod
    def update(
        cls,
        song_id: int,
        data: UpdateSong,
    ) -> None:
        cls.song_id(
            song_id,
        )

        cls.artist_id(
            data["artist_id"],
        )

        cls.title(
            data["title"],
        )

        cls.status(
            data["status"],
        )

        cls.normalize_isrc(data.get("isrc"))

    # ==========================================================
    # DELETE
    # ==========================================================

    @classmethod
    def delete(
        cls,
        song_id: int,
    ) -> None:
        cls.song_id(
            song_id,
        )

    # ==========================================================
    # BULK
    # ==========================================================

    @classmethod
    def bulk(
        cls,
        song_ids: list[int],
    ) -> None:
        if not song_ids:
            raise ValueError(
                "No songs selected."
            )

        for song_id in song_ids:
            cls.song_id(song_id)
