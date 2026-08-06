"""
Artists Update Service
======================

Business logic untuk memperbarui artist.
"""

from __future__ import annotations

from app.music.repositories.artists.repository import (
    ArtistRepository,
)
from app.music.repositories.artists.types import (
    ArtistDetail,
    UpdateArtist,
)
from app.music.repositories.channels.repository import (
    ChannelRepository,
)

from .duplicate import (
    ArtistDuplicateService,
)
from .validator import (
    ArtistValidator,
)


class ArtistUpdateService:
    """
    Business logic untuk update artist.
    """

    # ==========================================================
    # UPDATE
    # ==========================================================

    @classmethod
    def update(
        cls,
        artist_id: int,
        data: UpdateArtist,
    ) -> ArtistDetail:
        """
        Update artist.

        Workflow

        1. Validate payload
        2. Validate artist exists
        3. Validate channel exists
        4. Check duplicate name
        5. Update artist
        6. Return updated artist
        """

        ArtistValidator.update(
            artist_id,
            data,
        )

        if not ArtistRepository.exists(
            artist_id,
        ):
            raise ValueError(
                "Artist not found."
            )

        if not ChannelRepository.exists(
            data["channel_id"],
        ):
            raise ValueError(
                "Channel not found."
            )

        ArtistDuplicateService.check(
            channel_id=data["channel_id"],
            name=data["name"],
            exclude_artist_id=artist_id,
        )

        ArtistRepository.update(
            artist_id,
            data,
        )

        return ArtistRepository.detail(
            artist_id,
        )
