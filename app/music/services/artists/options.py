from __future__ import annotations

from psycopg2.extras import DictCursor

from app.music.repositories.artists.repository import (
    ArtistRepository,
)


class ArtistOptionService:
    """
    Business logic untuk option artist.
    """

    @staticmethod
    def options(
        cursor: DictCursor,
    ) -> list[dict]:
        """
        Return artist options.
        """

        return ArtistRepository.get_simple_list(
            cursor,
        )

    @staticmethod
    def by_channel(
        cursor: DictCursor,
        channel_id: int,
    ) -> list[dict]:
        """
        Return artist options by channel.
        """

        return ArtistRepository.get_by_channel_simple_list(
            cursor,
            channel_id,
        )
