"""
Artists Bulk Service
====================

Business logic untuk operasi massal Artists.
"""

from __future__ import annotations

from app.music.repositories.artists.bulk import (
    ArtistBulkRepository,
)
from app.music.repositories.channels.repository import (
    ChannelRepository,
)

from .validator import (
    ArtistValidator,
)


class ArtistBulkService:
    """
    Business logic untuk operasi bulk artists.
    """

    # ==========================================================
    # UPDATE CHANNEL
    # ==========================================================

    @classmethod
    def update_channel(
        cls,
        artist_ids: list[int],
        channel_id: int,
    ) -> int:
        """
        Move multiple artists to another channel.
        """

        ArtistValidator.bulk(
            artist_ids,
        )

        ArtistValidator.channel_id(
            channel_id,
        )

        if not ChannelRepository.exists(
            channel_id,
        ):
            raise ValueError(
                "Channel not found."
            )

        return ArtistBulkRepository.update_channel(
            artist_ids,
            channel_id,
        )

    # ==========================================================
    # DELETE
    # ==========================================================

    @classmethod
    def delete(
        cls,
        artist_ids: list[int],
    ) -> int:
        """
        Delete multiple artists.
        """

        ArtistValidator.bulk(
            artist_ids,
        )

        return ArtistBulkRepository.delete(
            artist_ids,
        )
