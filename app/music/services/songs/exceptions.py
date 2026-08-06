"""
Songs Exceptions
================

Exceptions untuk feature Songs.
"""

from __future__ import annotations


# ==========================================================
# BASE
# ==========================================================

class SongException(Exception):
    """
    Base exception.
    """


# ==========================================================
# NOT FOUND
# ==========================================================

class SongNotFoundError(SongException):
    """
    Song not found.
    """


class ArtistNotFoundError(SongException):
    """
    Artist not found.
    """


class ChannelNotFoundError(SongException):
    """
    Channel not found.
    """


# ==========================================================
# DUPLICATE
# ==========================================================

class SongAlreadyExistsError(SongException):
    """
    Song already exists.
    """


# ==========================================================
# DELETE
# ==========================================================

class SongDeleteError(SongException):
    """
    Delete failed.
    """


# ==========================================================
# BULK
# ==========================================================

class BulkSongError(SongException):
    """
    Bulk operation failed.
    """


class EmptySelectionError(SongException):
    """
    No songs selected.
    """


# ==========================================================
# DATABASE
# ==========================================================

class SongDatabaseError(SongException):
    """
    Database error.
    """


__all__ = [
    "SongException",
    "SongNotFoundError",
    "ArtistNotFoundError",
    "ChannelNotFoundError",
    "SongAlreadyExistsError",
    "SongDeleteError",
    "BulkSongError",
    "EmptySelectionError",
    "SongDatabaseError",
]
