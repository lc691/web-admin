"""
Artist CRUD Router
"""

from fastapi import (
    APIRouter,
    Query,
    status,
)
from fastapi.responses import JSONResponse

from app.music.artists.schemas import (
    ArtistCreate,
    ArtistDetail,
    ArtistUpdate,
)

from app.music.services.artists.service import ArtistService

from app.music.services.artists.exceptions import (
    ArtistAlreadyExistsError,
    ArtistDatabaseError,
    ArtistDeleteError,
    ArtistHasSongsError,
    ArtistNotFoundError,
    ChannelNotFoundError,
    InvalidArtistNameError,
    InvalidChannelError,
)

router = APIRouter()


# =====================================================
# DETAIL
# =====================================================

@router.get(
    "/{artist_id}",
    response_model=ArtistDetail,
    summary="Get artist detail",
    description="Get detailed artist information by ID",
)
def detail(
    artist_id: int,
    include_songs: bool = Query(
        True,
        description="Include songs",
    ),
):
    """
    Get artist detail.
    """
    try:
        return ArtistService.get_detail(
            artist_id=artist_id,
            include_songs=include_songs,
        )

    except ArtistNotFoundError as exc:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "success": False,
                "error": "Artist not found",
                "message": str(exc),
                "artist_id": artist_id,
            },
        )

    except ArtistDatabaseError as exc:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": "Database error",
                "message": str(exc),
            },
        )

    except Exception as exc:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": "Internal server error",
                "message": str(exc),
            },
        )

# =====================================================
# CREATE
# =====================================================

@router.post(
    "/",
    response_model=ArtistDetail,
    status_code=status.HTTP_201_CREATED,
    summary="Create artist",
    description="Create a new artist",
)
def create(
    data: ArtistCreate,
):
    """
    Create artist.
    """
    try:
        return ArtistService.create(
            channel_id=data.channel_id,
            name=data.name,
        )

    except (
        ArtistAlreadyExistsError,
        InvalidArtistNameError,
        InvalidChannelError,
        ChannelNotFoundError,
    ) as exc:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "error": "Validation error",
                "message": str(exc),
                "details": getattr(exc, "details", None),
            },
        )

    except ArtistDatabaseError as exc:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": "Database error",
                "message": str(exc),
            },
        )

    except Exception as exc:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": "Internal server error",
                "message": str(exc),
            },
        )

# =====================================================
# UPDATE
# =====================================================

@router.put(
    "/{artist_id}",
    response_model=ArtistDetail,
    summary="Update artist",
    description="Update an existing artist",
)
def update(
    artist_id: int,
    data: ArtistUpdate,
):
    """
    Update artist.
    """
    try:
        return ArtistService.update(
            artist_id=artist_id,
            channel_id=data.channel_id,
            name=data.name,
        )

    except ArtistNotFoundError as exc:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "success": False,
                "error": "Artist not found",
                "message": str(exc),
                "artist_id": artist_id,
            },
        )

    except (
        ArtistAlreadyExistsError,
        InvalidArtistNameError,
        InvalidChannelError,
        ChannelNotFoundError,
    ) as exc:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "error": "Validation error",
                "message": str(exc),
                "details": getattr(exc, "details", None),
            },
        )

    except ArtistDatabaseError as exc:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": "Database error",
                "message": str(exc),
            },
        )

    except Exception as exc:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": "Internal server error",
                "message": str(exc),
            },
        )

# =====================================================
# DELETE
# =====================================================

@router.delete(
    "/{artist_id}",
    summary="Delete artist",
    description="Delete an artist",
)
def delete(
    artist_id: int,
    force: bool = Query(
        False,
        description="Force delete even if artist has songs",
    ),
):
    """
    Delete artist.
    """
    try:
        return ArtistService.delete(
            artist_id=artist_id,
            force=force,
        )

    except ArtistNotFoundError as exc:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                "success": False,
                "error": "Artist not found",
                "message": str(exc),
                "artist_id": artist_id,
            },
        )

    except ArtistHasSongsError as exc:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "success": False,
                "error": "Artist has songs",
                "message": str(exc),
                "artist_id": artist_id,
                "song_count": getattr(exc, "details", {}).get(
                    "song_count",
                    0,
                ),
            },
        )

    except ArtistDeleteError as exc:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "error": "Delete failed",
                "message": str(exc),
            },
        )

    except ArtistDatabaseError as exc:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": "Database error",
                "message": str(exc),
            },
        )

    except Exception as exc:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "error": "Internal server error",
                "message": str(exc),
            },
        )


# =====================================================
# EXPORT
# =====================================================

__all__ = [
    "router",
]