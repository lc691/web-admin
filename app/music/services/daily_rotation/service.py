"""Business service Daily Rotation dengan transaksi atomik."""
from __future__ import annotations
from app.core.database import get_dict_cursor
from app.music.repositories.daily_rotation.songs import get_rotation_songs
from app.music.repositories.daily_rotation.usage import (
    get_active_title_cooldowns,
    get_used_song_ids,
    insert_usage,
)

from app.music.repositories.daily_rotation.batches import (
    create_batch,
    insert_batch_items,
    complete_batch,
)
from .exceptions import NoEligibleSongsError
from .formatter import build_txt
from .rotation import build_rotation
from .validator import validate_target

# Satu lock global untuk seluruh proses Daily Rotation.
# Transaction-level lock otomatis dilepas saat commit/rollback.
ADVISORY_LOCK_KEY = 724819203


def export_daily_rotation(target: int | None = None) -> dict:
    """Buat batch, TXT, snapshot item, dan usage dalam satu transaksi.

    Tidak memakai tabel song_usage/song_export_batches milik export lama.
    """
    validate_target(target)

    with get_dict_cursor(commit=True) as (cursor, conn):
        cursor.execute("SELECT pg_advisory_xact_lock(%s)", (ADVISORY_LOCK_KEY,))

        stock = get_rotation_songs(cursor)
        cooldown_titles = get_active_title_cooldowns(cursor)
        used_song_ids = get_used_song_ids(cursor)

        selected = build_rotation(
            stock,
            cooldown_titles,
            target,
            used_song_ids,
        )

        if not selected:
            raise NoEligibleSongsError(
                "Tidak ada lagu yang memenuhi cooldown global 72 jam. "
                "Coba lagi setelah ada judul yang melewati masa cooldown."
            )

        # Format dilakukan sebelum penyimpanan; kegagalan format membatalkan transaksi.
        txt_content = build_txt(selected)
        batch_id = create_batch(cursor, len(selected))
        insert_batch_items(cursor, batch_id, selected)

        usage_rows = [
            (
                batch_id,
                song["id"],
                song["title"],
                song["title_normalized"],
                song["channel_id"],
                song.get("channel"),
            )
            for song in selected
        ]
        insert_usage(cursor, usage_rows)

        complete_batch(cursor, batch_id)

        return {
            "batch_id": batch_id,
            "total_songs": len(selected),
            "txt": txt_content,
            "songs": selected,
        }
