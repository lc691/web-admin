"""
Channel Blacklist Create Route

Route untuk menambahkan channel ke blacklist.
"""

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.core.database import get_dict_cursor_dep
from app.music.services.channels.blacklists import ChannelBlacklistService

router = APIRouter(tags=["Channel Blacklists"])


@router.post("/create")
async def create_blacklist(
    request: Request,
    channel_id: int = Form(...),
    db=Depends(get_dict_cursor_dep),
) -> RedirectResponse:
    """
    Tambahkan channel ke blacklist.
    
    Args:
        request: FastAPI Request
        channel_id: Channel ID yang akan diblacklist
        db: Database cursor
        
    Returns:
        Redirect ke halaman daftar blacklist
    """
    cursor, conn = db
    
    try:
        result = ChannelBlacklistService.create(cursor, conn, channel_id)
        conn.commit()
        
        request.session["flash"] = {
            "message": result.get("message", "Channel berhasil diblacklist"),
            "type": "success"
        }
        
    except ValueError as e:
        request.session["flash"] = {
            "message": str(e),
            "type": "error"
        }
        
    except Exception as e:
        conn.rollback()
        request.session["flash"] = {
            "message": f"Gagal menambah blacklist: {str(e)}",
            "type": "error"
        }
    
    return RedirectResponse(
        "/blacklists",
        status_code=303,
    )