"""
Songs CRUD Router - Complete Implementation
===========================================

API routes untuk CRUD operations Songs:
- GET /{id} - Get song detail
- POST / - Create song
- PUT /{id} - Update song
- DELETE /{id} - Delete song
- PATCH /{id}/status - Update status only
- PATCH /{id}/title - Update title only
"""

from fastapi import APIRouter, Query, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Optional

from app.music.songs.schema import (
    SongCreate,
    SongUpdate,
    APIResponse,
    APIErrorResponse,
)
from app.music.services.songs.service import SongService
from app.music.services.songs.exceptions import (
    SongNotFoundError,
    SongAlreadyExistsError,
    InvalidSongDataError,
    InvalidSongTitleError,
    InvalidSongStatusError,
)

router = APIRouter(
    prefix="",
    tags=["Songs API - CRUD"],
)


# ==========================================================
# DETAIL
# ==========================================================

@router.get(
    "/{song_id}",
    response_model=APIResponse,
    summary="Get song detail",
    description="Get detailed song information by ID"
)
async def get_song(
    song_id: int,
    include_stats: bool = Query(True, description="Include statistics"),
):
    """
    Get song detail by ID.
    
    Args:
        song_id: Song ID
        include_stats: Include statistics
        
    Returns:
        Song detail
    """
    try:
        song = SongService.get_by_id(
            song_id,
            include_stats=include_stats,
        )
        
        return APIResponse(
            data=song,
            message="Song retrieved successfully"
        )
        
    except SongNotFoundError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=APIErrorResponse(
                status_code=404,
                error="SongNotFound",
                message=str(e),
                details=e.details if hasattr(e, 'details') else None,
            ).model_dump(),
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=APIErrorResponse(
                status_code=500,
                error="InternalError",
                message=str(e),
            ).model_dump(),
        )


# ==========================================================
# CREATE
# ==========================================================

@router.post(
    "/",
    response_model=APIResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create song",
    description="Create a new song with validation"
)
async def create_song(
    data: SongCreate,
):
    """
    Create a new song.
    
    Args:
        data: Song creation data
        
    Returns:
        Created song data
    """
    try:
        song = SongService.create(
            artist_id=data.artist_id,
            title=data.title,
            status=data.status.value if data.status else None,
            release_date=data.release_date,
        )
        
        return APIResponse(
            data=song,
            status_code=201,
            message="Song created successfully"
        )
        
    except (SongAlreadyExistsError, InvalidSongDataError, 
            InvalidSongTitleError, InvalidSongStatusError) as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=APIErrorResponse(
                status_code=400,
                error="ValidationError",
                message=str(e),
                details=e.details if hasattr(e, 'details') else None,
            ).model_dump(),
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=APIErrorResponse(
                status_code=500,
                error="InternalError",
                message=str(e),
            ).model_dump(),
        )


# ==========================================================
# UPDATE
# ==========================================================

@router.put(
    "/{song_id}",
    response_model=APIResponse,
    summary="Update song",
    description="Update an existing song with validation"
)
async def update_song(
    song_id: int,
    data: SongUpdate,
):
    """
    Update an existing song.
    
    Args:
        song_id: Song ID
        data: Song update data
        
    Returns:
        Updated song data
    """
    try:
        song = SongService.update(
            song_id=song_id,
            artist_id=data.artist_id,
            title=data.title,
            status=data.status.value if data.status else None,
            release_date=data.release_date,
        )
        
        return APIResponse(
            data=song,
            message="Song updated successfully"
        )
        
    except SongNotFoundError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=APIErrorResponse(
                status_code=404,
                error="SongNotFound",
                message=str(e),
            ).model_dump(),
        )
    except (SongAlreadyExistsError, InvalidSongDataError,
            InvalidSongTitleError, InvalidSongStatusError) as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=APIErrorResponse(
                status_code=400,
                error="ValidationError",
                message=str(e),
                details=e.details if hasattr(e, 'details') else None,
            ).model_dump(),
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=APIErrorResponse(
                status_code=500,
                error="InternalError",
                message=str(e),
            ).model_dump(),
        )


# ==========================================================
# DELETE
# ==========================================================

@router.delete(
    "/{song_id}",
    response_model=APIResponse,
    summary="Delete song",
    description="Delete a song"
)
async def delete_song(
    song_id: int,
    force: bool = Query(False, description="Force delete"),
):
    """
    Delete a song.
    
    Args:
        song_id: Song ID
        force: Force delete
        
    Returns:
        Deletion result
    """
    try:
        result = SongService.delete(song_id, force=force)
        
        return APIResponse(
            data=result,
            message=result.get('message', 'Song deleted successfully')
        )
        
    except SongNotFoundError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=APIErrorResponse(
                status_code=404,
                error="SongNotFound",
                message=str(e),
            ).model_dump(),
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=APIErrorResponse(
                status_code=500,
                error="InternalError",
                message=str(e),
            ).model_dump(),
        )


# ==========================================================
# UPDATE STATUS ONLY
# ==========================================================

@router.patch(
    "/{song_id}/status",
    response_model=APIResponse,
    summary="Update song status",
    description="Update only the song status"
)
async def update_song_status(
    song_id: int,
    status: str = Query(..., description="New status"),
):
    """
    Update only song status.
    
    Args:
        song_id: Song ID
        status: New status
        
    Returns:
        Updated song data
    """
    try:
        song = SongService.update_status(song_id, status)
        
        return APIResponse(
            data=song,
            message="Status updated successfully"
        )
        
    except SongNotFoundError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=APIErrorResponse(
                status_code=404,
                error="SongNotFound",
                message=str(e),
            ).model_dump(),
        )
    except InvalidSongStatusError as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=APIErrorResponse(
                status_code=400,
                error="InvalidStatus",
                message=str(e),
            ).model_dump(),
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=APIErrorResponse(
                status_code=500,
                error="InternalError",
                message=str(e),
            ).model_dump(),
        )


# ==========================================================
# UPDATE TITLE ONLY
# ==========================================================

@router.patch(
    "/{song_id}/title",
    response_model=APIResponse,
    summary="Update song title",
    description="Update only the song title"
)
async def update_song_title(
    song_id: int,
    title: str = Query(..., min_length=1, max_length=255, description="New title"),
):
    """
    Update only song title.
    
    Args:
        song_id: Song ID
        title: New title
        
    Returns:
        Updated song data
    """
    try:
        song = SongService.update_title(song_id, title)
        
        return APIResponse(
            data=song,
            message="Title updated successfully"
        )
        
    except SongNotFoundError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=APIErrorResponse(
                status_code=404,
                error="SongNotFound",
                message=str(e),
            ).model_dump(),
        )
    except InvalidSongTitleError as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=APIErrorResponse(
                status_code=400,
                error="InvalidTitle",
                message=str(e),
            ).model_dump(),
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=APIErrorResponse(
                status_code=500,
                error="InternalError",
                message=str(e),
            ).model_dump(),
        )


# ==========================================================
# EXPORT
# ==========================================================

__all__ = ['router']