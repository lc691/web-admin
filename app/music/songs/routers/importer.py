from __future__ import annotations

from fastapi import (
    APIRouter,
    Body,
    Depends,
    File,
    HTTPException,
    UploadFile,
)

from app.core.database import (
    get_dict_cursor_dep,
    get_dict_cursor_dep_commit,
)
from app.music.services.importer.service import ImportService
from app.music.services.importer.excel_service import import_channel_excel

router = APIRouter()


# ==========================================================
# IMPORT TEXT
# ==========================================================

@router.post("/import")
def import_songs(
    payload: dict = Body(...),
    db=Depends(get_dict_cursor_dep),
):
    cursor, conn = db

    try:
        result = ImportService.text(
            cursor=cursor,
            channel_id=payload["channel_id"],
            content=payload["content"],
        )

        conn.commit()
        return result

    except Exception:
        conn.rollback()
        raise


# ==========================================================
# IMPORT EXCEL (INSERT / UPDATE)
# ==========================================================

@router.post("/import/channel/{channel_id}")
def import_channel(
    channel_id: str,
    file: UploadFile = File(...),
    db=Depends(get_dict_cursor_dep_commit),
):
    """
    Impor workbook Excel hasil ekspor.

    channel_id:
      - ID channel tertentu, misalnya 1
      - all untuk workbook yang berisi semua channel
    """

    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(
            status_code=400,
            detail="File harus berformat .xlsx",
        )

    try:
        file_bytes = file.file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="File Excel kosong",
            )

        cursor, _ = db

        if channel_id.lower() == "all":
            target_channel_id = None
        else:
            try:
                target_channel_id = int(channel_id)
            except ValueError as exc:
                raise HTTPException(
                    status_code=400,
                    detail="Channel ID tidak valid",
                ) from exc

            cursor.execute(
                "SELECT id FROM channels WHERE id = %s",
                (target_channel_id,),
            )

            if not cursor.fetchone():
                raise HTTPException(
                    status_code=404,
                    detail="Channel tidak ditemukan",
                )

        result = import_channel_excel(
            cursor=cursor,
            file_bytes=file_bytes,
            channel_id=target_channel_id,
        )

        return result

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Gagal membaca atau mengimpor Excel: {exc}",
        ) from exc

    finally:
        file.file.close()
