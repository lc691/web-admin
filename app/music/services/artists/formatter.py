"""
Artists Formatter
=================

Formatter untuk feature Artists.

Formatter hanya bertanggung jawab mengubah
hasil repository menjadi format yang digunakan
oleh UI atau API.
"""

from __future__ import annotations

from app.music.repositories.artists.types import (
    ArtistDetail,
    ArtistListResult,
    ArtistRow,
    ArtistStatistics,
)


class ArtistFormatter:
    """
    Formatter untuk Artists.
    """

    # ==========================================================
    # ARTIST
    # ==========================================================

    @staticmethod
    def artist(
        artist: ArtistDetail | ArtistRow | None,
    ) -> dict | None:
        """
        Format single artist.
        """

        if artist is None:
            return None

        return dict(artist)

    # ==========================================================
    # ARTIST LIST
    # ==========================================================

    @classmethod
    def artists(
        cls,
        result: ArtistListResult,
    ) -> ArtistListResult:
        """
        Format artist list.
        """

        return {
            "total": result["total"],
            "filtered": result["filtered"],
            "artists": [
                cls.artist(artist)
                for artist in result["artists"]
            ],
        }

    # ==========================================================
    # STATISTICS
    # ==========================================================

    @staticmethod
    def statistics(
        statistics: ArtistStatistics,
    ) -> ArtistStatistics:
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
        result: ArtistListResult,
    ) -> dict:
        """
        Format DataTables response.
        """

        return {
            "recordsTotal": result["total"],
            "recordsFiltered": result["filtered"],
            "data": [
                cls.artist(artist)
                for artist in result["artists"]
            ],
        }
