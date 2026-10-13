"""
Base Repository
===============

Helper dasar untuk seluruh repository Public Website.
"""

from contextlib import contextmanager
from typing import Any, Dict, List, Optional, Tuple

from app.core.database import get_db_cursor
from app.utils.logger import log


class BaseRepository:
    """Repository dasar untuk operasi database."""

    def __init__(self) -> None:
        self._log = log

    @contextmanager
    def get_cursor(self):
        """Menyediakan database cursor dan connection."""
        try:
            with get_db_cursor() as (cursor, conn):
                yield cursor, conn
        except Exception as exc:
            self._log.error(
                f"[BaseRepository] Database error: {exc}",
                exc_info=True,
            )
            raise

    def _execute_query(
        self,
        query: str,
        params: Tuple[Any, ...] = (),
        fetch_one: bool = False,
    ) -> Any:
        """Menjalankan SELECT query."""
        try:
            with self.get_cursor() as (cursor, _):
                cursor.execute(query, params)

                if fetch_one:
                    return cursor.fetchone()

                return cursor.fetchall()

        except Exception as exc:
            self._log.error(
                f"[BaseRepository] Query error: {exc}\n"
                f"Query: {query}",
                exc_info=True,
            )
            raise

    @staticmethod
    def _format_rows(
        rows: List[tuple],
        columns: List[str],
    ) -> List[Dict[str, Any]]:
        """Mengubah banyak row menjadi list of dict."""
        return [
            dict(zip(columns, row))
            for row in rows
        ]

    @staticmethod
    def _format_row(
        row: Optional[tuple],
        columns: List[str],
    ) -> Optional[Dict[str, Any]]:
        """Mengubah satu row menjadi dict."""
        if row is None:
            return None

        return dict(zip(columns, row))
