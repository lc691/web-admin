"""
Public Website Repository
=========================

Repository khusus untuk mengambil data yang diperlukan
oleh Public Website DCSTV.

Repository hanya menangani akses database.
Business logic berada di service.py.
"""

from typing import Any, Dict, List, Optional

from app.core.database import get_db_cursor
from app.utils.logger import log


class PublicRepository:
    """Repository untuk data Public Website DCSTV."""

    # ==========================================================
    # TRENDING
    # ==========================================================

    @staticmethod
    def get_trending(limit: int = 10) -> List[Dict[str, Any]]:
        """
        Mengambil drama trending dari trending_cache.

        trending_cache sudah menyimpan:
        - rank
        - score
        - total_plays
        - title
        - thumbnail_url

        Jadi tidak perlu JOIN ke shows untuk kebutuhan
        tampilan trending dasar.
        """
        limit = max(1, min(limit, 50))

        try:
            with get_db_cursor() as (cursor, _):
                cursor.execute(
                    """
                    SELECT
                        tc.show_id,
                        tc.title,
                        tc.thumbnail_url,
                        tc.score,
                        tc.total_plays,
                        tc.last_played,
                        tc.rank
                    FROM trending_cache tc
                    WHERE tc.title IS NOT NULL
                    ORDER BY
                        CASE
                            WHEN tc.rank IS NULL THEN 999999
                            ELSE tc.rank
                        END ASC,
                        tc.score DESC
                    LIMIT %s
                    """,
                    (limit,),
                )

                rows = cursor.fetchall()

                return [
                    {
                        "show_id": row[0],
                        "title": row[1],
                        "thumbnail_url": row[2],
                        "score": row[3],
                        "total_plays": row[4],
                        "last_played": row[5],
                        "rank": row[6],
                    }
                    for row in rows
                ]

        except Exception as e:
            log.error(
                f"[PublicRepository] get_trending error: {e}",
                exc_info=True,
            )
            return []

    # ==========================================================
    # LATEST SHOWS
    # ==========================================================

    @staticmethod
    def get_latest_shows(limit: int = 10) -> List[Dict[str, Any]]:
        """
        Mengambil drama terbaru berdasarkan posted_at.
        """

        limit = max(1, min(limit, 50))

        try:
            with get_db_cursor() as (cursor, _):
                cursor.execute(
                    """
                    SELECT
                        s.id,
                        s.title,
                        s.sinopsis,
                        s.thumbnail,
                        s.thumbnail_url,
                        s.genre,
                        s.hashtags,
                        s.is_adult,
                        s.series_no,
                        s.is_completed,
                        s.posted_at,
                        s.created_at
                    FROM shows s
                    WHERE s.is_active = TRUE
                    ORDER BY
                        s.posted_at DESC NULLS LAST,
                        s.id DESC
                    LIMIT %s
                    """,
                    (limit,),
                )

                rows = cursor.fetchall()

                return [
                    {
                        "id": row[0],
                        "title": row[1],
                        "sinopsis": row[2],
                        "thumbnail": row[3],
                        "thumbnail_url": row[4],
                        "genre": row[5],
                        "hashtags": row[6],
                        "is_adult": row[7],
                        "series_no": row[8],
                        "is_completed": row[9],
                        "posted_at": row[10],
                        "created_at": row[11],
                    }
                    for row in rows
                ]

        except Exception as e:
            log.error(
                f"[PublicRepository] get_latest_shows error: {e}",
                exc_info=True,
            )
            return []

    # ==========================================================
    # POPULAR SHOWS
    # ==========================================================

    @staticmethod
    def get_popular_shows(limit: int = 10) -> List[Dict[str, Any]]:
        """
        Mengambil drama populer berdasarkan statistik show_ctr.

        Prioritas:
        1. clicks
        2. impressions
        3. ctr

        CTR saja tidak digunakan sebagai ranking utama karena
        jumlah impression yang terlalu kecil dapat menghasilkan
        CTR tinggi secara tidak representatif.
        """

        limit = max(1, min(limit, 50))

        try:
            with get_db_cursor() as (cursor, _):
                cursor.execute(
                    """
                    SELECT
                        s.id,
                        s.title,
                        s.sinopsis,
                        s.thumbnail,
                        s.thumbnail_url,
                        s.genre,
                        s.is_adult,
                        s.series_no,
                        s.is_completed,
                        c.impressions,
                        c.clicks,
                        c.ctr,
                        c.updated_at
                    FROM shows s
                    INNER JOIN show_ctr c
                        ON c.show_id = s.id
                    WHERE s.is_active = TRUE
                    ORDER BY
                        c.clicks DESC,
                        c.impressions DESC,
                        c.ctr DESC,
                        s.id DESC
                    LIMIT %s
                    """,
                    (limit,),
                )

                rows = cursor.fetchall()

                return [
                    {
                        "id": row[0],
                        "title": row[1],
                        "sinopsis": row[2],
                        "thumbnail": row[3],
                        "thumbnail_url": row[4],
                        "genre": row[5],
                        "is_adult": row[6],
                        "series_no": row[7],
                        "is_completed": row[8],
                        "impressions": row[9],
                        "clicks": row[10],
                        "ctr": row[11],
                        "updated_at": row[12],
                    }
                    for row in rows
                ]

        except Exception as e:
            log.error(
                f"[PublicRepository] get_popular_shows error: {e}",
                exc_info=True,
            )
            return []

    # ==========================================================
    # VIP PACKAGES
    # ==========================================================

    @staticmethod
    def get_vip_packages() -> List[Dict[str, Any]]:
        """
        Mengambil paket VIP aktif.

        Harga dan label sepenuhnya berasal dari database.
        """

        try:
            with get_db_cursor() as (cursor, _):
                cursor.execute(
                    """
                    SELECT
                        paket_name,
                        alias,
                        basic_days,
                        total_days,
                        is_promo_once,
                        display_label,
                        price,
                        created_at,
                        updated_at
                    FROM vip_packages
                    WHERE is_active = TRUE
                    ORDER BY
                        total_days ASC,
                        price ASC
                    """
                )

                rows = cursor.fetchall()

                return [
                    {
                        "paket_name": row[0],
                        "alias": row[1],
                        "basic_days": row[2],
                        "total_days": row[3],
                        "is_promo_once": row[4],
                        "display_label": row[5],
                        "price": row[6],
                        "created_at": row[7],
                        "updated_at": row[8],
                    }
                    for row in rows
                ]

        except Exception as e:
            log.error(
                f"[PublicRepository] get_vip_packages error: {e}",
                exc_info=True,
            )
            return []

    # ==========================================================
    # SHOW DETAIL
    # ==========================================================

    @staticmethod
    def get_show_by_id(show_id: int) -> Optional[Dict[str, Any]]:
        """Mengambil detail satu drama."""

        try:
            with get_db_cursor() as (cursor, _):
                cursor.execute(
                    """
                    SELECT
                        s.id,
                        s.title,
                        s.sinopsis,
                        s.thumbnail,
                        s.thumbnail_url,
                        s.hashtags,
                        s.genre,
                        s.is_adult,
                        s.series_no,
                        s.is_active,
                        s.is_completed,
                        s.source_id,
                        s.updated_at,
                        s.posted_at,
                        s.created_at
                    FROM shows s
                    WHERE s.id = %s
                    LIMIT 1
                    """,
                    (show_id,),
                )

                row = cursor.fetchone()

                if not row:
                    return None

                return {
                    "id": row[0],
                    "title": row[1],
                    "sinopsis": row[2],
                    "thumbnail": row[3],
                    "thumbnail_url": row[4],
                    "hashtags": row[5],
                    "genre": row[6],
                    "is_adult": row[7],
                    "series_no": row[8],
                    "is_active": row[9],
                    "is_completed": row[10],
                    "source_id": row[11],
                    "updated_at": row[12],
                    "posted_at": row[13],
                    "created_at": row[14],
                }

        except Exception as e:
            log.error(
                f"[PublicRepository] get_show_by_id error "
                f"show_id={show_id}: {e}",
                exc_info=True,
            )
            return None

    # ==========================================================
    # SHOW EPISODES
    # ==========================================================

    @staticmethod
    def get_show_episodes(show_id: int) -> List[Dict[str, Any]]:
        """
        Mengambil seluruh episode sebuah drama.

        Relasi:
            shows
              ↓
            show_files
              ↓
            files
        """

        try:
            with get_db_cursor() as (cursor, _):
                cursor.execute(
                    """
                    SELECT
                        sf.id,
                        sf.show_id,
                        sf.file_id,
                        sf.message_id,
                        sf.alias_name,
                        f.file_name,
                        f.file_type,
                        f.file_size,
                        f.message_id,
                        f.is_paid,
                        f.date_added
                    FROM show_files sf
                    INNER JOIN files f
                        ON f.id = sf.file_id
                    WHERE sf.show_id = %s
                    ORDER BY
                        sf.id ASC
                    """,
                    (show_id,),
                )

                rows = cursor.fetchall()

                return [
                    {
                        "id": row[0],
                        "show_id": row[1],
                        "file_id": row[2],
                        "message_id": row[3],
                        "alias_name": row[4],
                        "file_name": row[5],
                        "file_type": row[6],
                        "file_size": row[7],
                        "file_message_id": row[8],
                        "is_paid": row[9],
                        "date_added": row[10],
                    }
                    for row in rows
                ]

        except Exception as e:
            log.error(
                f"[PublicRepository] get_show_episodes error "
                f"show_id={show_id}: {e}",
                exc_info=True,
            )
            return []
