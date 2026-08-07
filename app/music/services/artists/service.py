"""
Artists Service
===============

Main orchestrator untuk feature Artists.

Seluruh endpoint hanya berinteraksi dengan
service ini.
"""

from __future__ import annotations

from app.music.repositories.artists.types import (
    ArtistDetail,
    ArtistFilters,
    ArtistListResult,
    ArtistStatistics,
    CreateArtist,
    UpdateArtist,
)

from .bulk import ArtistBulkService
from .create import ArtistCreateService
from .delete import ArtistDeleteService
from .detail import ArtistDetailService
from .filter import ArtistFilterService
from .search import ArtistSearchService
from .statistics import ArtistStatisticsService
from .update import ArtistUpdateService
from .options import (
    ArtistOptionsService,
)

class ArtistService:
    """
    Main orchestrator untuk feature Artists.
    """

    # ==========================================================
    # OPTIONS
    # ==========================================================

    @staticmethod
    def options(
        cursor,
    ) -> list[dict]:
        """
        Return artist options.
        """

        return ArtistOptionsService.options(
            cursor,
        )


    @staticmethod
    def options_by_channel(
        cursor,
        channel_id: int,
    ) -> list[dict]:
        """
        Return artist options by channel.
        """

        return ArtistOptionsService.options_by_channel(
            cursor,
            channel_id,
        )

    # ==========================================================
    # CREATE
    # ==========================================================

    @staticmethod
    def create(
        data: CreateArtist,
    ) -> ArtistDetail:
        return ArtistCreateService.create(
            data,
        )

    # ==========================================================
    # UPDATE
    # ==========================================================

    @staticmethod
    def update(
        artist_id: int,
        data: UpdateArtist,
    ) -> ArtistDetail:
        return ArtistUpdateService.update(
            artist_id,
            data,
        )

    # ==========================================================
    # DELETE
    # ==========================================================

    @staticmethod
    def delete(
        artist_id: int,
    ) -> ArtistDetail:
        return ArtistDeleteService.delete(
            artist_id,
        )

    # ==========================================================
    # DETAIL
    # ==========================================================

    @staticmethod
    def detail(
        artist_id: int,
    ) -> ArtistDetail:
        return ArtistDetailService.get(
            artist_id,
        )

    # ==========================================================
    # SEARCH
    # ==========================================================

    @staticmethod
    def search(
        *,
        filters: ArtistFilters,
        start: int,
        length: int,
        order_by: str = "a.id",
        descending: bool = True,
    ) -> ArtistListResult:
        return ArtistSearchService.search(
            filters=filters,
            start=start,
            length=length,
            order_by=order_by,
            descending=descending,
        )

    @staticmethod
    def datatable(
        *,
        draw: int,
        filters: ArtistFilters,
        start: int,
        length: int,
        order_column: int = 0,
        order_dir: str = "desc",
    ) -> dict:
        return ArtistSearchService.datatable(
            draw=draw,
            filters=filters,
            start=start,
            length=length,
            order_column=order_column,
            order_dir=order_dir,
        )

    # ==========================================================
    # FILTERS
    # ==========================================================

    @staticmethod
    def filters(
        *,
        keyword: str | None = None,
        channel_id: int | None = None,
    ) -> ArtistFilters:
        return ArtistFilterService.filters(
            keyword=keyword,
            channel_id=channel_id,
        )

    # ==========================================================
    # STATISTICS
    # ==========================================================

    @staticmethod
    def statistics(
        filters: ArtistFilters | None = None,
    ) -> ArtistStatistics:
        """
        Return artist statistics.
        """

        if filters is None:
            return ArtistStatisticsService.get()

        return ArtistStatisticsService.filtered(
            filters,
        )

    # ==========================================================
    # BULK
    # ==========================================================

    @staticmethod
    def bulk_update_channel(
        artist_ids: list[int],
        channel_id: int,
    ) -> int:
        return ArtistBulkService.update_channel(
            artist_ids,
            channel_id,
        )

    @staticmethod
    def bulk_delete(
        artist_ids: list[int],
    ) -> int:
        return ArtistBulkService.delete(
            artist_ids,
        )
