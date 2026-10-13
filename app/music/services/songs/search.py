"""
Songs Search Service
====================

Business logic untuk pencarian Songs.
"""

from __future__ import annotations

from app.music.repositories.songs.search import (
    SongSearchRepository,
)
from app.music.repositories.songs.types import (
    SongFilters,
    SongListResult,
)

from .formatter import SongFormatter


class SongSearchService:
    """
    Business logic untuk pencarian Songs.
    """

    ORDER_COLUMNS = {
        0: "s.id",          # checkbox
        1: "s.id",          # ID
        2: "s.title",
        3: "a.name",
        4: "c.name",
        5: "s.status",
        6: "s.release_date",
        7: "s.youtube_url",
    }

    # ==========================================================
    # SEARCH
    # ==========================================================

    @classmethod
    def search(
        cls,
        *,
        filters: SongFilters,
        start: int,
        length: int,
        order_by: str = "s.id",
        descending: bool = True,
    ) -> SongListResult:
        """
        Search songs.
        """

        result = SongSearchRepository.search(
            filters=filters,
            start=start,
            length=length,
            order_by=order_by,
            descending=descending,
        )

        return SongFormatter.songs(
            result,
        )

    # ==========================================================
    # DATATABLE
    # ==========================================================

    @classmethod
    def datatable(
        cls,
        *,
        draw: int,
        filters: SongFilters,
        start: int,
        length: int,
        order_column: int = 0,
        order_dir: str = "desc",
    ) -> dict:
        """
        Build DataTables response.
        """

        order_by = cls.ORDER_COLUMNS.get(
            order_column,
            "s.id",
        )

        descending = (
            order_dir.lower() == "desc"
        )

        result = cls.search(
            filters=filters,
            start=start,
            length=length,
            order_by=order_by,
            descending=descending,
        )

        response = SongFormatter.datatable(
            result,
        )

        response["draw"] = draw

        return response
