"""Repository riwayat permanen Daily Rotation."""
from __future__ import annotations


def get_active_title_cooldowns(cursor) -> set[str]:
    """Ambil judul yang masih dalam cooldown tepat 72 jam terakhir."""
    cursor.execute(
        """
        SELECT DISTINCT title_normalized
        FROM daily_rotation_usage
        WHERE used_at > NOW() - INTERVAL '72 hours'
          AND title_normalized IS NOT NULL
        """
    )
    return {row[0] for row in cursor.fetchall() if row[0]}


def insert_usage(cursor, rows: list[tuple]) -> None:
    """Simpan penggunaan tanpa menghapus atau menimpa riwayat sebelumnya."""
    if not rows:
        return
    cursor.executemany(
        """
        INSERT INTO daily_rotation_usage
            (batch_id, song_id, title, title_normalized,
             channel_id, channel_name, used_at)
        VALUES (%s, %s, %s, %s, %s, %s, NOW())
        """,
        rows,
    )


def get_used_song_ids(cursor) -> set[int]:
    """Ambil seluruh ID lagu yang pernah digunakan, tanpa batas waktu."""
    cursor.execute(
        """
        SELECT DISTINCT song_id
        FROM daily_rotation_usage
        WHERE song_id IS NOT NULL
        """
    )
    return {int(row[0]) for row in cursor.fetchall()}
