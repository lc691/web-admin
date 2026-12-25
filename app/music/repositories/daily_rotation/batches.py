"""Repository penyimpanan batch dan snapshot item Daily Rotation."""
from __future__ import annotations


def create_batch(cursor, total_songs: int) -> int:
    cursor.execute(
        """
        INSERT INTO daily_rotation_batches
            (day, total_songs, status, created_at)
        VALUES (
            EXTRACT(DAY FROM CURRENT_DATE)::INTEGER,
            %s,
            'processing',
            NOW()
        )
        RETURNING id
        """,
        (total_songs,),
    )

    row = cursor.fetchone()
    return int(row[0])


def insert_batch_items(cursor, batch_id: int, songs: list[dict]) -> None:
    """Simpan snapshot lagu saat batch dibuat."""
    if not songs:
        return

    values = [
        (
            batch_id,
            song.get("id"),
            song["title"],
            song.get("artist"),
            song.get("youtube_url"),
            song.get("status"),
            song.get("channel_id"),
            song.get("channel"),
            index,
        )
        for index, song in enumerate(songs, start=1)
    ]

    cursor.executemany(
        """
        INSERT INTO daily_rotation_batch_items
            (
                batch_id,
                song_id,
                title,
                artist,
                youtube_url,
                song_status,
                channel_id,
                channel_name,
                order_index
            )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        values,
    )


def complete_batch(cursor, batch_id: int) -> None:
    """Tandai batch selesai setelah seluruh data berhasil disimpan."""
    cursor.execute(
        """
        UPDATE daily_rotation_batches
        SET status = 'completed',
            completed_at = NOW()
        WHERE id = %s
        """,
        (batch_id,),
    )


def get_batches(cursor, limit: int = 30) -> list[dict]:
    """Ambil daftar riwayat batch."""
    cursor.execute(
        """
        SELECT
            id,
            day,
            total_songs,
            status,
            created_at,
            completed_at
        FROM daily_rotation_batches
        ORDER BY created_at DESC, id DESC
        LIMIT %s
        """,
        (limit,),
    )

    return [dict(row) for row in cursor.fetchall()]


def get_batch_detail(cursor, batch_id: int) -> dict | None:
    """Ambil detail batch beserta snapshot lagu."""
    cursor.execute(
        """
        SELECT
            id,
            day,
            total_songs,
            status,
            created_at,
            completed_at
        FROM daily_rotation_batches
        WHERE id = %s
        """,
        (batch_id,),
    )

    row = cursor.fetchone()

    if not row:
        return None

    batch = dict(row)

    cursor.execute(
        """
        SELECT
            order_index,
            song_id,
            title,
            artist,
            youtube_url,
            song_status,
            channel_id,
            channel_name
        FROM daily_rotation_batch_items
        WHERE batch_id = %s
        ORDER BY order_index ASC
        """,
        (batch_id,),
    )

    batch["items"] = [dict(item) for item in cursor.fetchall()]

    return batch


def delete_batch(cursor, batch_id: int) -> bool:
    # Pastikan batch tersedia
    cursor.execute(
        """
        SELECT id
        FROM daily_rotation_batches
        WHERE id = %s
        FOR UPDATE
        """,
        (batch_id,)
    )

    if not cursor.fetchone():
        return False

    # Hapus riwayat penggunaan lagu
    # cursor.execute(
    #     """
    #     DELETE FROM daily_rotation_usage
    #     WHERE batch_id = %s
    #     """,
    #     (batch_id,)
    # )

    # Hapus snapshot lagu
    cursor.execute(
        """
        DELETE FROM daily_rotation_batch_items
        WHERE batch_id = %s
        """,
        (batch_id,)
    )

    # Hapus batch
    cursor.execute(
        """
        DELETE FROM daily_rotation_batches
        WHERE id = %s
        """,
        (batch_id,)
    )

    return cursor.rowcount > 0
