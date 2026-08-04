"""
Songs Formatter
===============

Formatter untuk feature Songs.

Formatter hanya bertanggung jawab mengubah
hasil repository menjadi format yang digunakan
oleh UI atau API.
"""

from __future__ import annotations

from app.music.repositories.songs.types import (
    SongDetail,
    SongListResult,
    SongRow,
    SongStatistics,
)


class SongFormatter:
    """
    Formatter untuk Songs.
    """

    # ==========================================================
    # SONG
    # ==========================================================

    @staticmethod
    def song(
        song: SongDetail | SongRow | None,
    ) -> dict | None:
        """
        Format single song.
        """

        if song is None:
            return None

        return dict(song)

    # ==========================================================
    # SONG LIST
    # ==========================================================

    @classmethod
    def songs(
        cls,
        result: SongListResult,
    ) -> SongListResult:
        """
        Format song list.
        """

        return {
            "total": result["total"],
            "filtered": result["filtered"],
            "songs": [
                cls.song(song)
                for song in result["songs"]
            ],
        }

    # ==========================================================
    # STATISTICS
    # ==========================================================

    @staticmethod
    def statistics(
        statistics: SongStatistics,
    ) -> SongStatistics:
        """
        Format statistics.
        """

        return dict(
            statistics,
        )

    # ==========================================================
    # DATATABLE
    # ==========================================================

    @classmethod
    def datatable(
        cls,
        result: SongListResult,
    ) -> dict:
        """
        Format DataTables response.
        """

        return {
            "recordsTotal": result["total"],
            "recordsFiltered": result["filtered"],
            "data": [
                cls.song(song)
                for song in result["songs"]
            ],
        }
