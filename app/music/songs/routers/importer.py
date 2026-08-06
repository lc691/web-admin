from __future__ import annotations

from fastapi import APIRouter, Body, Depends

from app.core.database import get_dict_cursor_dep
from app.music.services.importer.service import ImportService

router = APIRouter()


@router.post("/import")
def import_songs(
    payload: dict = Body(...),
    db=Depends(get_dict_cursor_dep),
):
    cursor, conn = db

    result = ImportService.text(
        cursor=cursor,
        channel_id=payload["channel_id"],
        content=payload["content"],
    )

    conn.commit()

    return result
