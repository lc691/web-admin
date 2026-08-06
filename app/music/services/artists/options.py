"""
Artists Options Service
=======================

Business logic untuk dropdown Artist.
"""

from __future__ import annotations

from app.music.repositories.artists.repository import (
    ArtistRepository,
)


class ArtistOptionsService:
    """
    Business logic untuk artist options.
    """

    # ==========================================================
    # OPTIONS
    # ==========================================================

    @staticmethod
    def options(
        cursor,
    ) -> list[dict]:
        """
        Return all artist options.
        """

        return ArtistRepository.options(
            cursor,
        )

    # ==========================================================
    # OPTIONS BY CHANNEL
    # ==========================================================

    @staticmethod
    def options_by_channel(
        cursor,
        channel_id: int,
    ) -> list[dict]:
        """
        Return artist options by channel.
        """

        return ArtistRepository.options_by_channel(
            cursor,
            channel_id,
        )
