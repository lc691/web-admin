"""
Artists Validator
=================

Validation helpers untuk feature Artists.

Validator tidak mengakses database dan tidak
mengandung query SQL.
"""

from __future__ import annotations

from app.music.repositories.artists.types import (
    ArtistFilters,
    CreateArtist,
    UpdateArtist,
)


class ArtistValidator:
    """
    Validator untuk Artists.
    """

    MAX_NAME_LENGTH = 255

    # ==========================================================
    # NAME
    # ==========================================================

    @classmethod
    def name(
        cls,
        name: str,
    ) -> None:
        name = name.strip()

        if not name:
            raise ValueError(
                "Name is required."
            )

        if len(name) > cls.MAX_NAME_LENGTH:
            raise ValueError(
                f"Name must not exceed {cls.MAX_NAME_LENGTH} characters."
            )

    # ==========================================================
    # CHANNEL
    # ==========================================================

    @staticmethod
    def channel_id(
        channel_id: int,
    ) -> None:
        if channel_id <= 0:
            raise ValueError(
                "Invalid channel."
            )

    # ==========================================================
    # ARTIST ID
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
    # CREATE
    # ==========================================================

    @classmethod
    def create(
        cls,
        data: CreateArtist,
    ) -> None:
        cls.channel_id(
            data["channel_id"],
        )

        cls.name(
            data["name"],
        )

    # ==========================================================
    # UPDATE
    # ==========================================================

    @classmethod
    def update(
        cls,
        artist_id: int,
        data: UpdateArtist,
    ) -> None:
        cls.artist_id(
            artist_id,
        )

        cls.channel_id(
            data["channel_id"],
        )

        cls.name(
            data["name"],
        )

    # ==========================================================
    # DELETE
    # ==========================================================

    @classmethod
    def delete(
        cls,
        artist_id: int,
    ) -> None:
        cls.artist_id(
            artist_id,
        )

    # ==========================================================
    # BULK
    # ==========================================================

    @classmethod
    def bulk(
        cls,
        artist_ids: list[int],
    ) -> None:
        if not artist_ids:
            raise ValueError(
                "No artists selected."
            )

        for artist_id in artist_ids:
            cls.artist_id(
                artist_id,
            )

    # ==========================================================
    # FILTERS
    # ==========================================================

    @classmethod
    def filters(
        cls,
        filters: ArtistFilters,
    ) -> None:
        """
        Validate artist filters.
        """

        channel_id = filters.get(
            "channel_id",
        )

        if (
            channel_id is not None
            and channel_id <= 0
        ):
            raise ValueError(
                "Invalid channel."
            )
