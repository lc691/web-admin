"""Songs Search Service."""

from __future__ import annotations

from app.music.repositories.songs.search import SongSearchRepository
from app.music.repositories.songs.types import SongFilters, SongListResult
from .formatter import SongFormatter


class SongSearchService:
    ORDER_COLUMNS = {
        0: "s.id", 1: "s.id", 2: "s.title", 3: "a.name",
        4: "c.name", 5: "s.status", 6: "s.release_date", 7: "s.youtube_url",
    }

    @classmethod
    def search(
        cls, *, filters: SongFilters, start: int, length: int,
        order_by: str = "s.id", descending: bool = True,
    ) -> SongListResult:
        result = SongSearchRepository.search(
            filters=filters, start=start, length=length,
            order_by=order_by, descending=descending,
        )
        return SongFormatter.songs(result)

    @classmethod
    def fetch_all(cls, *, filters: SongFilters) -> list[dict]:
        """Mengambil semua hasil filter, tidak terpengaruh pagination."""
        return SongSearchRepository.fetch_all(filters=filters)

    @classmethod
    def datatable(
        cls, *, draw: int, filters: SongFilters, start: int, length: int,
        order_column: int = 0, order_dir: str = "desc",
    ) -> dict:
        order_by = cls.ORDER_COLUMNS.get(order_column, "s.id")
        result = cls.search(
            filters=filters, start=start, length=length,
            order_by=order_by, descending=order_dir.lower() == "desc",
        )
        response = SongFormatter.datatable(result)
        response["draw"] = draw
        return response
