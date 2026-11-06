"""
Channel Redirects

Handle redirect untuk URL channel.
"""

from fastapi import APIRouter
from fastapi.responses import RedirectResponse
from starlette.status import HTTP_302_FOUND

router = APIRouter(tags=["Channels Pages"])


@router.get("/admin/channels/{channel_id}/view")
async def redirect_to_detail(
    channel_id: int,
):
    """
    Redirect ke halaman detail channel.
    """
    return RedirectResponse(
        url=f"/channels/{channel_id}",
        status_code=HTTP_302_FOUND
    )


@router.get("/admin/channels/{channel_id}/edit")
async def redirect_to_edit(
    channel_id: int,
):
    """
    Redirect ke halaman edit channel.
    """
    return RedirectResponse(
        url=f"/channels/{channel_id}/edit",
        status_code=HTTP_302_FOUND
    )
