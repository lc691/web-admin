"""
Artists Create Service
======================

Business logic untuk membuat artist baru.
"""

from __future__ import annotations

from app.music.repositories.artists.repository import (
    ArtistRepository,
)
from app.music.repositories.artists.types import (
    ArtistDetail,
    CreateArtist,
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


class ArtistCreateService:
    """
    Business logic untuk create artist.
    """

    # ==========================================================
    # CREATE
    # ==========================================================

    @classmethod
    def create(
        cls,
        data: CreateArtist,
    ) -> ArtistDetail:
        """
        Create new artist.

        Workflow

        1. Validate payload
        2. Validate channel
        3. Check duplicate
        4. Insert artist
        5. Return created artist
        """

        ArtistValidator.create(
            data,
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
        )

        artist_id = ArtistRepository.create(
            data,
        )

        return ArtistRepository.detail(
            artist_id,
        )
