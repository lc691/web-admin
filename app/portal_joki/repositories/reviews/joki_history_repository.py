"""Repository riwayat aktivitas khusus Joki."""

from app.core.database import get_clean_dict_cursor


class JokiHistoryRepository:

    @staticmethod
    def get_reviews(joki_id: int, status: int, limit: int, offset: int):
        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT
                    r.*,
                    p.tanggal,
                    p.kloter_id,
                    p.target_judul,
                    p.absen_awal,
                    p.absen_akhir,
                    p.status AS assignment_status
                FROM portal_joki_review r
                JOIN portal_joki_penugasan p
                    ON p.id = r.penugasan_id
                WHERE p.joki_id = %s
                  AND r.status = %s
                ORDER BY r.reviewed_at DESC NULLS LAST, r.id DESC
                LIMIT %s OFFSET %s
                """,
                (joki_id, status, limit, offset),
            )
            return cur.fetchall()

    @staticmethod
    def get_completed(joki_id: int, limit: int, offset: int):
        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT
                    p.*,
                    r.status AS review_status,
                    r.komentar AS review_komentar,
                    r.reviewed_by,
                    r.reviewed_at
                FROM portal_joki_penugasan p
                LEFT JOIN LATERAL (
                    SELECT
                        status,
                        komentar,
                        reviewed_by,
                        reviewed_at
                    FROM portal_joki_review
                    WHERE penugasan_id = p.id
                    ORDER BY reviewed_at DESC NULLS LAST, id DESC
                    LIMIT 1
                ) r ON TRUE
                WHERE p.joki_id = %s
                  AND p.status = 3
                ORDER BY p.updated_at DESC NULLS LAST, p.id DESC
                LIMIT %s OFFSET %s
                """,
                (joki_id, limit, offset),
            )
            return cur.fetchall()


    @staticmethod
    def count_reviews(joki_id: int, status: int) -> int:
        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM portal_joki_review r
                JOIN portal_joki_penugasan p ON p.id = r.penugasan_id
                WHERE p.joki_id = %s AND r.status = %s
                """,
                (joki_id, status),
            )
            return int(cur.fetchone()["total"] or 0)

    @staticmethod
    def count_completed(joki_id: int) -> int:
        with get_clean_dict_cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*) AS total
                FROM portal_joki_penugasan
                WHERE joki_id = %s AND status = 3
                """,
                (joki_id,),
            )
            return int(cur.fetchone()["total"] or 0)
