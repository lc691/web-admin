"""
Channel Blacklist Delete Route

Route untuk menghapus channel dari blacklist.
"""

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.core.database import get_dict_cursor_dep
from app.music.services.channels.blacklists import ChannelBlacklistService

router = APIRouter(tags=["Channel Blacklists"])


@router.post("/{blacklist_id}/delete")
async def delete_blacklist(
    request: Request,
    blacklist_id: int,
    db=Depends(get_dict_cursor_dep),
) -> RedirectResponse:
    """
    Hapus channel dari blacklist.
    
    Args:
        request: FastAPI Request
        blacklist_id: ID blacklist yang akan dihapus
        db: Database cursor
        
    Returns:
        Redirect ke halaman daftar blacklist
    """
    cursor, conn = db
    
    try:
        result = ChannelBlacklistService.delete(cursor, conn, blacklist_id)
        conn.commit()
        
        request.session["flash"] = {
            "message": result.get("message", "Channel berhasil diunblock"),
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
            "message": f"Gagal menghapus blacklist: {str(e)}",
            "type": "error"
        }
    
    return RedirectResponse(
        "/blacklists",
        status_code=303,
    )