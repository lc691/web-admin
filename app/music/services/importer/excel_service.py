from __future__ import annotations

from datetime import date, datetime
from io import BytesIO
from typing import Any

from openpyxl import load_workbook


def _clean(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _parse_date(value: Any):
    if value in (None, ""):
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"Tanggal rilis tidak valid: {text!r}")


def import_channel_excel(cursor, file_bytes: bytes, channel_id: int | None = None):
    """
    Import/update Excel per baris. channel_id=None berarti workbook boleh
    memuat beberapa channel (export semua channel).
    Baris gagal di-rollback menggunakan SAVEPOINT; baris berikutnya diteruskan.
    """
    wb = load_workbook(BytesIO(file_bytes), read_only=True, data_only=True)
    updated = inserted = skipped = 0
    errors = []

    try:
        for ws in wb.worksheets:
            if ws.title.strip().upper() == "SUMMARY":
                continue

            rows = ws.iter_rows(values_only=True)
            try:
                header_row = next(rows)
            except StopIteration:
                continue

            headers = {_clean(value).casefold(): idx for idx, value in enumerate(header_row) if value is not None}
            if "judul" not in headers or "artis" not in headers:
                continue

            def get(row, name, default=None):
                idx = headers.get(name.casefold())
                return default if idx is None or idx >= len(row) else row[idx]

            for excel_row, row in enumerate(rows, start=2):
                title = _clean(get(row, "Judul"))
                artist_name = _clean(get(row, "Artis"))
                if not title:
                    skipped += 1
                    errors.append({"sheet": ws.title, "row": excel_row, "reason": "Judul kosong; baris dilewati"})
                    continue

                savepoint = f"excel_row_{excel_row}"
                cursor.execute(f"SAVEPOINT {savepoint}")
                try:
                    song_id_raw = get(row, "Song ID")
                    artist_id_raw = get(row, "Artist ID")
                    row_channel_raw = get(row, "Channel ID")
                    target_artist_raw = get(row, "Target Artist ID")
                    row_channel_id = int(row_channel_raw) if row_channel_raw not in (None, "") else channel_id

                    if row_channel_id is None:
                        raise ValueError("Channel ID wajib diisi untuk impor semua channel")
                    if channel_id is not None and row_channel_id != channel_id:
                        raise ValueError(f"Channel ID pada baris tidak sesuai dengan channel tujuan ({channel_id})")

                    song_id = int(song_id_raw) if song_id_raw not in (None, "") else None
                    artist_id = int(artist_id_raw) if artist_id_raw not in (None, "") else None
                    target_artist_id = int(target_artist_raw) if target_artist_raw not in (None, "") else None
                    release_date = _parse_date(get(row, "Tanggal Rilis"))
                    status = _clean(get(row, "Status Rilis")) or "review"
                    youtube_url = _clean(get(row, "YouTube URL")) or None

                    # Tentukan artis aktif. Target Artist ID hanya digunakan untuk memindahkan lagu.
                    if target_artist_id is not None:
                        cursor.execute(
                            "SELECT id, channel_id FROM artists WHERE id = %s",
                            (target_artist_id,),
                        )
                        target_artist = cursor.fetchone()
                        if not target_artist:
                            raise ValueError(f"Target Artist ID {target_artist_id} tidak ditemukan")
                        if target_artist["channel_id"] != row_channel_id:
                            raise ValueError("Artis tujuan harus berada pada channel yang sama")
                        artist_id = target_artist_id

                    elif artist_id is None:
                        if not artist_name:
                            raise ValueError("Artist ID atau nama artis wajib diisi")
                        cursor.execute(
                            """SELECT id FROM artists
                               WHERE channel_id = %s AND lower(trim(name)) = lower(trim(%s))
                               LIMIT 1""",
                            (row_channel_id, artist_name),
                        )
                        artist = cursor.fetchone()
                        if artist:
                            artist_id = artist["id"]
                        else:
                            cursor.execute(
                                "INSERT INTO artists (channel_id, name) VALUES (%s, %s) RETURNING id",
                                (row_channel_id, artist_name),
                            )
                            artist_id = cursor.fetchone()["id"]

                    cursor.execute(
                        "SELECT id, artist_id, title FROM songs WHERE id = %s",
                        (song_id,),
                    ) if song_id is not None else None
                    existing_song = cursor.fetchone() if song_id is not None else None
                    if song_id is not None and not existing_song:
                        raise ValueError(f"Song ID {song_id} tidak ditemukan")

                    # Snapshot tersembunyi "Nama Artis Asli" membedakan rename yang disengaja
                    # dari baris lain yang masih berisi nama lama untuk artis yang sama.
                    if existing_song and target_artist_id is None and artist_name:
                        current_artist_id = existing_song["artist_id"]
                        cursor.execute(
                            """SELECT id, channel_id, name FROM artists WHERE id = %s""",
                            (current_artist_id,),
                        )
                        current_artist = cursor.fetchone()
                        if not current_artist:
                            raise ValueError("Artis lama tidak ditemukan")
                        if current_artist["channel_id"] != row_channel_id:
                            raise ValueError("Song ID bukan milik channel pada baris Excel")

                        original_artist_name = _clean(get(row, "Nama Artis Asli"))
                        if (
                            original_artist_name
                            and artist_name.casefold() != original_artist_name.casefold()
                            and _clean(current_artist["name"]).casefold() != artist_name.casefold()
                        ):
                            cursor.execute(
                                """UPDATE artists SET name = %s, updated_at = CURRENT_TIMESTAMP
                                   WHERE id = %s""",
                                (artist_name, current_artist_id),
                            )
                        artist_id = current_artist_id

                    # Pastikan artis tujuan/aktif ada pada channel yang sesuai.
                    cursor.execute(
                        "SELECT id, channel_id FROM artists WHERE id = %s",
                        (artist_id,),
                    )
                    active_artist = cursor.fetchone()
                    if not active_artist:
                        raise ValueError(f"Artist ID {artist_id} tidak ditemukan")
                    if active_artist["channel_id"] != row_channel_id:
                        raise ValueError("Artis lagu harus berada pada channel yang sama")

                    # Cek tabrakan judul sebelum INSERT/UPDATE. Baris duplikat dilewati.
                    cursor.execute(
                        """SELECT id FROM songs
                           WHERE artist_id = %s
                             AND lower(trim(title)) = lower(trim(%s))
                             AND (%s IS NULL OR id <> %s)
                           LIMIT 1""",
                        (artist_id, title, song_id, song_id),
                    )
                    collision = cursor.fetchone()
                    if collision:
                        raise ValueError(f"Judul duplikat pada artis tujuan (Song ID {collision['id']})")

                    if song_id is None:
                        cursor.execute(
                            """INSERT INTO songs
                               (artist_id, title, status, release_date, youtube_url)
                               VALUES (%s, %s, %s, %s, %s)""",
                            (artist_id, title, status, release_date, youtube_url),
                        )
                        inserted += 1
                    else:
                        cursor.execute(
                            """UPDATE songs SET
                                   artist_id = %s,
                                   title = %s,
                                   status = %s,
                                   release_date = %s,
                                   youtube_url = COALESCE(%s, youtube_url),
                                   updated_at = CURRENT_TIMESTAMP
                               WHERE id = %s""",
                            (artist_id, title, status, release_date, youtube_url, song_id),
                        )
                        updated += 1

                    cursor.execute(f"RELEASE SAVEPOINT {savepoint}")

                except Exception as exc:
                    cursor.execute(f"ROLLBACK TO SAVEPOINT {savepoint}")
                    cursor.execute(f"RELEASE SAVEPOINT {savepoint}")
                    skipped += 1
                    errors.append({"sheet": ws.title, "row": excel_row, "song_id": _clean(get(row, "Song ID")), "reason": str(exc)})
    finally:
        wb.close()

    return {
        "success": True,
        "updated": updated,
        "inserted": inserted,
        "skipped": skipped,
        "errors": errors,
        "message": f"Impor selesai: {updated} diperbarui, {inserted} ditambahkan, {skipped} dilewati.",
    }
