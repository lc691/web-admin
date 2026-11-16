"""
Songs Export Router
===================
"""

# ==========================================================
# [locked] IMPORT DEPENDENSI
# ==========================================================
# Bagian ini tidak boleh diubah karena menentukan modul,
# service, repository, dan dependency yang dipakai router.
# ==========================================================

from __future__ import annotations

import random
import re
import json
from datetime import datetime

from fastapi import APIRouter, Depends, Form, HTTPException, Query
from fastapi.responses import Response, StreamingResponse

from app.core.database import get_dict_cursor_dep
from app.music.repositories.export.channel_repository import (
    ChannelExportRepository,
)
from app.music.repositories.export.types import ExportMode
from app.music.services.export.channel_service import (
    export_all_channels_excel,
    export_channel_excel,
)
from app.music.services.export.service import export, export_exists, status
from app.music.repositories.export.joki import get_active_joki


# ==========================================================
# [locked] INISIALISASI ROUTER
# ==========================================================
# Router utama untuk seluruh endpoint export.
# ==========================================================

router = APIRouter()


# ==========================================================
# EXPORT (STATIC)
# ==========================================================


# ==========================================================
# [locked] ENDPOINT: EXPORT TXT (POST /export-txt)
# ==========================================================
# Fungsi: mengekspor daftar lagu terpilih menjadi file .txt
# dengan format penomoran, pencarian YouTube, dan separator
# setiap 10 baris.
# Alur: validasi input -> query DB -> shuffle & pair ->
#       susun teks -> kirim sebagai Response attachment.
# ==========================================================

@router.post("/export-txt")
def export_txt(
    song_ids: list[int] = Form(...),
    db=Depends(get_dict_cursor_dep),
):
    # [locked] Step 1: validasi input song_ids tidak kosong.
    if not song_ids:
        raise HTTPException(400, "Tidak ada lagu dipilih")

    # [locked] Step 2: ambil cursor dari dependency DB.
    cursor, _ = db

    # [locked] Step 3: siapkan placeholder IN (...) sesuai jumlah id.
    placeholders = ",".join(["%s"] * len(song_ids))

    # [locked] Step 4: query lagu + nama artis berdasarkan id.
    cursor.execute(
        f"""
        SELECT songs.id, songs.title, artists.name AS artist
        FROM songs
        JOIN artists ON songs.artist_id = artists.id
        WHERE songs.id IN ({placeholders})
        """,
        tuple(song_ids),
    )
    songs = cursor.fetchall()

    # [locked] Step 5: jika tidak ada lagu ditemukan, kirim 404.
    if not songs:
        raise HTTPException(404, "Lagu tidak ditemukan")

    # [locked] Step 6: acak urutan lagu (shuffle).
    random.shuffle(songs)

    # [locked] Step 7: duplikasi setiap lagu menjadi 2 entri (pair).
    paired_songs = []
    for song in songs:
        paired_songs.extend([song, song])

    # [locked] Step 8: siapkan penampung baris teks.
    lines = []
    total = len(paired_songs)

    # [locked] Step 9: susun setiap baris teks (nomor, judul, artis, URL YT).
    for i, song in enumerate(paired_songs, start=1):
        num = ((i - 1) % 10) + 1
        title = song["title"].strip().lower()
        artist = song["artist"].strip().lower()
        query = f"{title} {artist}".replace(" ", "+")
        yt_url = f"https://www.youtube.com/results?search_query={query}"
        lines.append(f"{num}. 🇺🇲 Judul: {title} {artist}\n{yt_url}")

        # [locked] Step 10: tambahkan separator tiap 10 baris (kecuali terakhir).
        if i % 10 == 0 and i != total:
            lines.append("=======================")

    # [locked] Step 11: gabungkan baris menjadi teks final.
    text = "\n\n".join(lines)

    # [locked] Step 12: nama file berdasarkan tanggal hari ini.
    filename = datetime.now().strftime("%d-%m-%Y") + ".txt"

    # [locked] Step 13: kembalikan sebagai Response attachment .txt.
    return Response(
        content=text,
        media_type="text/plain",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


# ==========================================================
# [locked] ENDPOINT: EXPORT STATUS (GET /export/status)
# ==========================================================
# Fungsi: mengembalikan status export berdasarkan mode.
# ==========================================================

@router.get("/joki")
def list_active_joki():
    """Daftar joki aktif untuk form alokasi export."""
    return get_active_joki()


@router.get("/export/status")
def export_status(mode: ExportMode = "normal"):
    # [locked] Delegasikan ke service status().
    return status(mode=mode)


# ==========================================================
# [locked] ENDPOINT: EXPORT EXISTS (GET /export/exists)
# ==========================================================
# Fungsi: mengecek apakah file export untuk hari & mode tertentu
# sudah ada.
# ==========================================================

@router.get("/export/exists")
def check_export_exists(
    day: int = Query(..., ge=1),
    mode: ExportMode = Query("normal"),
):
    # [locked] Delegasikan ke service export_exists().
    return {
        "exists": export_exists(
            day=day,
            mode=mode,
        )
    }


# ==========================================================
# [locked] ENDPOINT: EXPORT PLAYLIST PER HARI (GET /export/day/{day})
# ==========================================================
# Fungsi: menghasilkan file .txt playlist untuk hari tertentu
# dengan opsi mode, label, duplikasi, limit channel, dsb.
# ==========================================================

@router.get("/export/day/{day}")
def export_playlist(
    day: int,
    mode: ExportMode = Query("normal"),
    allocations: str = Query("[]"),
    duplicate: int = Query(2, ge=1, le=20),
    channel_limit: int = Query(2, ge=1),
    excluded_channels: list[int] = Query([]),
    testing: bool = Query(False),
) -> Response:
    # [locked] Step 1: panggil service export() dengan seluruh parameter.
    try:
        try:
            parsed_allocations = json.loads(allocations)
        except (TypeError, json.JSONDecodeError) as exc:
            raise ValueError("Format alokasi joki tidak valid.") from exc

        text = export(
            day=day,
            mode=mode,
            allocations=parsed_allocations,
            duplicate=duplicate,
            channel_limit=channel_limit,
            excluded_channels=excluded_channels,
            testing=testing,
        )
    # [locked] Step 2: jika service melempar ValueError, ubah jadi HTTP 409.
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    # [locked] Step 3: tentukan suffix nama file (testing atau bukan).
    suffix = "_testing" if testing else ""
    filename = f"{mode}_day_{day}{suffix}.txt"

    # [locked] Step 4: kembalikan sebagai Response attachment .txt.
    return Response(
        content=text,
        media_type="text/plain; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ==========================================================
# [locked] ENDPOINT: EXPORT CHANNEL (GET /export/channel/{channel_id})
# ==========================================================
# Fungsi: mengekspor lagu berdasarkan channel menjadi file .xlsx.
# Jika channel_id == "all", ekspor semua channel.
# ==========================================================

@router.get("/export/channel/{channel_id}")
def export_channel(channel_id: str, db=Depends(get_dict_cursor_dep)):
    # [locked] Step 1: ambil cursor dari dependency DB.
    cursor, _ = db

    # [locked] Step 2: cabang khusus untuk semua channel.
    if channel_id == "all":
        # [locked] Ambil seluruh lagu dari semua channel.
        songs = ChannelExportRepository.all_channels(cursor)
        # [locked] Bangun file excel gabungan.
        file = export_all_channels_excel(songs)
        # [locked] Nama file default.
        filename = "all_channels.xlsx"
    else:
        # [locked] Step 3: validasi channel_id numerik.
        try:
            channel_id_int = int(channel_id)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Channel ID tidak valid",
            )

        # [locked] Step 4: ambil nama channel dari database.
        cursor.execute(
            "SELECT name FROM channels WHERE id = %s",
            (channel_id_int,),
        )
        channel = cursor.fetchone()

        # [locked] Step 5: jika channel tidak ada, kirim 404.
        if not channel:
            raise HTTPException(
                status_code=404,
                detail="Channel tidak ditemukan",
            )

        # [locked] Step 6: ambil lagu berdasarkan channel.
        songs = ChannelExportRepository.songs_by_channel(
            cursor,
            channel_id_int,
        )

        # [locked] Step 7: bangun file excel untuk channel tersebut.
        file = export_channel_excel(songs, channel_id_int)

        # [locked] Step 8: gunakan nama channel sebagai nama file,
        # bersihkan karakter ilegal untuk nama file.
        channel_name = channel["name"]
        safe_name = re.sub(
            r'[<>:"/\\|?*\x00-\x1f]',
            "_",
            channel_name,
        ).strip(" .")

        # [locked] Step 9: fallback nama file jika kosong.
        filename = f"{safe_name or f'channel_{channel_id_int}'}.xlsx"

    # [locked] Step 10: kembalikan file .xlsx sebagai StreamingResponse.
    return StreamingResponse(
        file,
        media_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
