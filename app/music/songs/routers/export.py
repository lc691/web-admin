"""
Songs Export Router
===================
"""

from __future__ import annotations

import random
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Query
from fastapi.responses import Response, HTMLResponse
from app.core.database import get_dict_cursor_dep
from app.music.repositories.export.types import ExportMode
from app.music.services.export.service import (
    export,
    status,
    export_exists,
)

from fastapi.responses import StreamingResponse
from app.music.repositories.export.channel_repository import (
    ChannelExportRepository,
)
from app.music.services.export.channel_service import (
    export_channel_excel,
    export_all_channels_excel,
)

router = APIRouter()


# ==========================================================
# 7. EXPORT (STATIC)
# ==========================================================

@router.post("/export-txt")
def export_txt(
    song_ids: list[int] = Form(...),
    db=Depends(get_dict_cursor_dep),
):
    if not song_ids:
        raise HTTPException(400, "Tidak ada lagu dipilih")

    cursor, _ = db

    placeholders = ",".join(["%s"] * len(song_ids))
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

    if not songs:
        raise HTTPException(404, "Lagu tidak ditemukan")

    # Shuffle and pair
    random.shuffle(songs)
    paired_songs = []
    for song in songs:
        paired_songs.extend([song, song])

    lines = []
    total = len(paired_songs)

    for i, song in enumerate(paired_songs, start=1):
        num = ((i - 1) % 10) + 1
        title = song["title"].strip().lower()
        artist = song["artist"].strip().lower()
        query = f"{title} {artist}".replace(" ", "+")
        yt_url = f"https://www.youtube.com/results?search_query={query}"
        lines.append(f"{num}. 🇺🇲 Judul: {title} {artist}\n{yt_url}")

        if i % 10 == 0 and i != total:
            lines.append("=======================")

    text = "\n\n".join(lines)
    filename = datetime.now().strftime("%d-%m-%Y") + ".txt"

    return Response(
        content=text,
        media_type="text/plain",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/export/status")
def export_status(
    mode: ExportMode = "normal",
):
    return status(mode=mode)


@router.get("/export/exists")
def check_export_exists(
    day: int = Query(..., ge=1),
    mode: ExportMode = Query("normal"),
):
    return {
        "exists": export_exists(
            day=day,
            mode=mode,
        )
    }


@router.get("/export/day/{day}")
def export_playlist(
    day: int,
    mode: ExportMode = Query("normal"),
    selected_labels: list[str] = Query([]),
    duplicate: int = Query(2, ge=1, le=20),
    channel_limit: int = Query(2, ge=1),
    excluded_channels: list[int] = Query([]),
    testing: bool = Query(False),
) -> Response:
    try:
        text = export(
            day=day,
            mode=mode,
            selected_labels=selected_labels,
            duplicate=duplicate,
            channel_limit=channel_limit,
            excluded_channels=excluded_channels,
            testing=testing,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    suffix = "_testing" if testing else ""
    filename = f"{mode}_day_{day}{suffix}.txt"

    return Response(
        content=text,
        media_type="text/plain; charset=utf-8",
        headers={
            "Content-Disposition": (
                f'attachment; filename="{filename}"'
            )
        },
    )



@router.get("/export/channel/{channel_id}")
def export_channel(
    channel_id: str,
    db=Depends(get_dict_cursor_dep),
):

    cursor, _ = db


    # ==================================================
    # ALL CHANNELS
    # ==================================================

    if channel_id == "all":


        songs = ChannelExportRepository.all_channels(
            cursor
        )


        if not songs:

            raise HTTPException(
                404,
                "Tidak ada lagu"
            )


        file = export_all_channels_excel(
            songs
        )


        filename = "all_channels.xlsx"



    # ==================================================
    # SINGLE CHANNEL
    # ==================================================

    else:


        songs = ChannelExportRepository.songs_by_channel(
            cursor,
            int(channel_id),
        )


        if not songs:

            raise HTTPException(
                404,
                "Tidak ada lagu pada channel ini"
            )



        file = export_channel_excel(
            songs,
            channel_id,
        )


        filename = f"channel_{channel_id}.xlsx"



    return StreamingResponse(

        file,

        media_type=
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",

        headers={
            "Content-Disposition":
            f'attachment; filename="{filename}"'
        }
    )
