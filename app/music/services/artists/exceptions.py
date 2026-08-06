"""
Artists Exceptions
==================

Exceptions untuk feature Artists.
"""

from __future__ import annotations


# ==========================================================
# BASE
# ==========================================================

class ArtistException(Exception):
    """
    Base exception.
    """


# ==========================================================
# NOT FOUND
# ==========================================================

class ArtistNotFoundError(ArtistException):
    """
    Artist not found.
    """


class ChannelNotFoundError(ArtistException):
    """
    Channel not found.
    """


# ==========================================================
# DUPLICATE
# ==========================================================

class ArtistAlreadyExistsError(ArtistException):
    """
    Artist already exists.
    """


# ==========================================================
# DELETE
# ==========================================================

class ArtistDeleteError(ArtistException):
    """
    Delete failed.
    """


# ==========================================================
# BULK
# ==========================================================

class BulkArtistError(ArtistException):
    """
    Bulk operation failed.
    """


class EmptySelectionError(ArtistException):
    """
    No artist selected.
    """


# ==========================================================
# DATABASE
# ==========================================================

class ArtistDatabaseError(ArtistException):
    """
    Database error.
    """


__all__ = [
    "ArtistException",
    "ArtistNotFoundError",
    "ChannelNotFoundError",
    "ArtistAlreadyExistsError",
    "ArtistDeleteError",
    "BulkArtistError",
    "EmptySelectionError",
    "ArtistDatabaseError",
]
