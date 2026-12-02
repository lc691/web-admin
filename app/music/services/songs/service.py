"""
Songs Service
=============

Main orchestrator untuk feature Songs.

Seluruh endpoint hanya berinteraksi dengan
service ini.
"""

from __future__ import annotations

from datetime import date

from app.music.repositories.songs.types import (
    CreateSong,
    SongDetail,
    SongFilters,
    SongListResult,
    SongStatistics,
    SongStatus,
    UpdateSong,
    DuplicateArtistFilter,
)

from .bulk import SongBulkService
from .create import SongCreateService
from .delete import SongDeleteService
from .detail import SongDetailService
from .filter import SongFilterService
from .search import SongSearchService
from .statistics import SongStatisticsService
from .update import SongUpdateService


class SongService:
    """
    Main orchestrator untuk feature Songs.
    """

    # ==========================================================
    # CREATE
    # ==========================================================

    @staticmethod
    def create(
        data: CreateSong,
    ) -> SongDetail:
        return SongCreateService.create(
            data,
        )

    # ==========================================================
    # UPDATE
    # ==========================================================

    @staticmethod
    def update(
        song_id: int,
        data: UpdateSong,
    ) -> SongDetail:
        return SongUpdateService.update(
            song_id,
            data,
        )

    # ==========================================================
    # DELETE
    # ==========================================================

    @staticmethod
    def delete(
        song_id: int,
    ) -> SongDetail:
        return SongDeleteService.delete(
            song_id,
        )

    # ==========================================================
    # DETAIL
    # ==========================================================

    @staticmethod
    def detail(
        song_id: int,
    ) -> SongDetail:
        return SongDetailService.detail(
            song_id,
        )

    # ==========================================================
    # SEARCH
    # ==========================================================

    @staticmethod
    def search(
        *,
        filters: SongFilters,
        start: int,
        length: int,
        order_by: str = "s.id",
        descending: bool = True,
    ) -> SongListResult:
        return SongSearchService.search(
            filters=filters,
            start=start,
            length=length,
            order_by=order_by,
            descending=descending,
        )

    @staticmethod
    def copy_list(*, filters: SongFilters) -> list[dict]:
        """Ambil seluruh lagu sesuai filter untuk fitur Copy List."""
        return SongSearchService.fetch_all(filters=filters)

    @staticmethod
    def datatable(
        *,
        draw: int,
        filters: SongFilters,
        start: int,
        length: int,
        order_column: int = 0,
        order_dir: str = "desc",
    ) -> dict:
        return SongSearchService.datatable(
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
        artist_id: int | None = None,
        status: SongStatus | None = None,
        duplicate_artist: DuplicateArtistFilter | None = None,
    ) -> SongFilters:

        return SongFilterService.filters(
            keyword=keyword,
            channel_id=channel_id,
            artist_id=artist_id,
            status=status,
            duplicate_artist=duplicate_artist,
        )

    # ==========================================================
    # STATISTICS
    # ==========================================================

    @staticmethod
    def statistics(
        filters: SongFilters | None = None,
    ) -> SongStatistics:
        """
        Return song statistics.
        """

        if filters is None:
            return SongStatisticsService.get()

        return SongStatisticsService.filtered(
            filters,
        )

    # ==========================================================
    # BULK
    # ==========================================================

    @staticmethod
    def bulk_update_status(
        song_ids: list[int],
        status: SongStatus,
    ) -> int:
        return SongBulkService.update_status(
            song_ids,
            status,
        )

    @staticmethod
    def bulk_update_artist(
        song_ids: list[int],
        artist_id: int,
    ) -> int:
        return SongBulkService.update_artist(
            song_ids,
            artist_id,
        )

    @staticmethod
    def bulk_update_release_date(
        song_ids: list[int],
        release_date: date | None,
    ) -> int:
        return SongBulkService.update_release_date(
            song_ids,
            release_date,
        )

    @staticmethod
    def bulk_update_isrc(
        song_ids: list[int],
        isrc: str | None,
    ) -> int:
        return SongBulkService.update_isrc(
            song_ids,
            isrc,
        )

    @staticmethod
    def bulk_delete(
        song_ids: list[int],
    ) -> int:
        return SongBulkService.delete(
            song_ids,
        )
