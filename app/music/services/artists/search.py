"""
Artists Search Service
======================

Business logic untuk pencarian Artists.
"""

from __future__ import annotations

from app.music.repositories.artists.search import (
    ArtistSearchRepository,
)
from app.music.repositories.artists.types import (
    ArtistFilters,
    ArtistListResult,
)

from .formatter import ArtistFormatter


class ArtistSearchService:
    """
    Business logic untuk pencarian Artists.
    """

    ORDER_COLUMNS = {
        0: "a.id",          # checkbox
        1: "a.id",          # ID
        2: "a.name",
        3: "c.name",
        4: "song_count",
        5: "uploaded_songs",
        6: "pending_songs",
        7: "a.created_at",
    }

    # ==========================================================
    # SEARCH
    # ==========================================================

    @classmethod
    def search(
        cls,
        *,
        filters: ArtistFilters,
        start: int,
        length: int,
        order_by: str = "a.id",
        descending: bool = True,
    ) -> ArtistListResult:
        """
        Search artists.
        """

        result = ArtistSearchRepository.search(
            filters=filters,
            start=start,
            length=length,
            order_by=order_by,
            descending=descending,
        )

        return ArtistFormatter.artists(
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
        filters: ArtistFilters,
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
            "a.id",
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

        response = ArtistFormatter.datatable(
            result,
        )

        response["draw"] = draw

        return response
