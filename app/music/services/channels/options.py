# app/music/services/channels/options.py

from __future__ import annotations

from app.music.repositories.channels.repository import (
    ChannelRepository,
)


class ChannelOptionService:
    """
    Business logic untuk option channel.
    """

    @staticmethod
    def options(
        cursor,
    ) -> list[dict]:
        """
        Return channel options.
        """

        return ChannelRepository.get_simple_list(
            cursor,
        )
