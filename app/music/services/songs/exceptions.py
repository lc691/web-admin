"""
Songs Exceptions - Complete Implementation
==========================================

Exception hierarchy untuk semua error yang terkait dengan Song operations.
Menggunakan inheritance untuk memudahkan error handling dan logging.
"""

from typing import Any, Dict, List, Optional


# =====================================================
# BASE EXCEPTION
# =====================================================

class SongException(Exception):
    """
    Base Exception untuk Song module.
    """

    default_message = "Terjadi kesalahan pada Song."

    def __init__(
        self,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        code: Optional[str] = None
    ):
        self.message = message or self.default_message
        self.details = details or {}
        self.code = code or self.__class__.__name__
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for API response."""
        return {
            'error': self.__class__.__name__,
            'message': self.message,
            'code': self.code,
            'details': self.details,
        }


# =====================================================
# NOT FOUND ERRORS
# =====================================================

class SongNotFoundError(SongException):
    """Song tidak ditemukan."""
    default_message = "Song tidak ditemukan."

    def __init__(
        self,
        song_id: Optional[int] = None,
        title: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if song_id:
            message = f"Song dengan ID '{song_id}' tidak ditemukan"
            code = 'SONG_NOT_FOUND_BY_ID'
        elif title:
            message = f"Song dengan judul '{title}' tidak ditemukan"
            code = 'SONG_NOT_FOUND_BY_TITLE'
        else:
            message = self.default_message
            code = 'SONG_NOT_FOUND'

        details = details or {}
        if song_id:
            details['song_id'] = song_id
        if title:
            details['title'] = title

        super().__init__(message, details, code)


class SongsNotFoundError(SongException):
    """Multiple songs tidak ditemukan."""
    default_message = "Beberapa song tidak ditemukan."

    def __init__(
        self,
        song_ids: List[int],
        not_found: List[int],
        details: Optional[Dict[str, Any]] = None
    ):
        message = f"{len(not_found)} dari {len(song_ids)} song tidak ditemukan"
        code = 'SONGS_NOT_FOUND'

        details = details or {}
        details['requested_ids'] = song_ids
        details['not_found_ids'] = not_found
        details['found_count'] = len(song_ids) - len(not_found)

        super().__init__(message, details, code)


class ArtistNotFoundError(SongException):
    """Artist tidak ditemukan."""
    default_message = "Artist tidak ditemukan."

    def __init__(
        self,
        artist_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if artist_id:
            message = f"Artist dengan ID '{artist_id}' tidak ditemukan"
            code = 'ARTIST_NOT_FOUND'
        else:
            message = self.default_message
            code = 'ARTIST_NOT_FOUND'

        details = details or {}
        if artist_id:
            details['artist_id'] = artist_id

        super().__init__(message, details, code)


class ChannelNotFoundError(SongException):
    """Channel tidak ditemukan."""
    default_message = "Channel tidak ditemukan."

    def __init__(
        self,
        channel_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if channel_id:
            message = f"Channel dengan ID '{channel_id}' tidak ditemukan"
            code = 'CHANNEL_NOT_FOUND'
        else:
            message = self.default_message
            code = 'CHANNEL_NOT_FOUND'

        details = details or {}
        if channel_id:
            details['channel_id'] = channel_id

        super().__init__(message, details, code)


# =====================================================
# DUPLICATE ERRORS
# =====================================================

class SongAlreadyExistsError(SongException):
    """Song sudah ada."""
    default_message = "Song sudah ada."

    def __init__(
        self,
        title: Optional[str] = None,
        artist_id: Optional[int] = None,
        existing_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if title and artist_id:
            message = f"Song '{title}' sudah ada untuk artist ini"
        elif title:
            message = f"Song '{title}' sudah ada"
        else:
            message = self.default_message

        code = 'SONG_ALREADY_EXISTS'

        details = details or {}
        if title:
            details['title'] = title
        if artist_id:
            details['artist_id'] = artist_id
        if existing_id:
            details['existing_id'] = existing_id

        super().__init__(message, details, code)


class SongTitleConflictError(SongException):
    """Konflik judul song untuk artist yang sama."""
    default_message = "Judul song sudah digunakan untuk artist ini."

    def __init__(
        self,
        title: str,
        artist_id: int,
        existing_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        message = f"Song '{title}' sudah ada untuk artist ID {artist_id}"
        code = 'SONG_TITLE_CONFLICT'

        details = details or {}
        details['title'] = title
        details['artist_id'] = artist_id
        if existing_id:
            details['existing_id'] = existing_id

        super().__init__(message, details, code)


# =====================================================
# VALIDATION ERRORS
# =====================================================

class InvalidSongTitleError(SongException):
    """Judul song tidak valid."""
    default_message = "Judul song tidak valid."

    def __init__(
        self,
        title: Optional[str] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Judul song '{title}' tidak valid: {reason}" if title else f"Judul song tidak valid: {reason}"
        else:
            message = self.default_message

        code = 'INVALID_SONG_TITLE'

        details = details or {}
        if title:
            details['title'] = title
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


class InvalidSongStatusError(SongException):
    """Status song tidak valid."""
    default_message = "Status song tidak valid."

    def __init__(
        self,
        status: Optional[str] = None,
        valid_statuses: Optional[List[str]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if status:
            message = f"Status '{status}' tidak valid"
        else:
            message = self.default_message

        if valid_statuses:
            message += f". Status yang valid: {', '.join(valid_statuses)}"

        code = 'INVALID_SONG_STATUS'

        details = details or {}
        if status:
            details['status'] = status
        if valid_statuses:
            details['valid_statuses'] = valid_statuses

        super().__init__(message, details, code)


class InvalidSongDataError(SongException):
    """Data song tidak valid."""
    default_message = "Data song tidak valid."

    def __init__(
        self,
        errors: Optional[Dict[str, str]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        message = "Data song tidak valid. Periksa field yang salah."
        code = 'INVALID_SONG_DATA'

        details = details or {}
        if errors:
            details['errors'] = errors
            details['error_count'] = len(errors)

        super().__init__(message, details, code)


class InvalidReleaseDateError(SongException):
    """Tanggal rilis tidak valid."""
    default_message = "Tanggal rilis tidak valid."

    def __init__(
        self,
        release_date: Optional[str] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Tanggal rilis '{release_date}' tidak valid: {reason}"
        else:
            message = self.default_message

        code = 'INVALID_RELEASE_DATE'

        details = details or {}
        if release_date:
            details['release_date'] = release_date
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


# =====================================================
# DELETE ERRORS
# =====================================================

class SongDeleteError(SongException):
    """Gagal menghapus song."""
    default_message = "Gagal menghapus song."

    def __init__(
        self,
        song_id: Optional[int] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal menghapus song: {reason}"
        elif song_id:
            message = f"Gagal menghapus song ID {song_id}"
        else:
            message = self.default_message

        code = 'SONG_DELETE_ERROR'

        details = details or {}
        if song_id:
            details['song_id'] = song_id
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


# =====================================================
# BULK ERRORS
# =====================================================

class BulkSongError(SongException):
    """Error operasi bulk song."""
    default_message = "Operasi bulk song gagal."

    def __init__(
        self,
        failed_ids: Optional[List[int]] = None,
        errors: Optional[List[Dict[str, Any]]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        message = "Operasi bulk song gagal"
        if failed_ids:
            message += f" untuk {len(failed_ids)} song"

        code = 'BULK_SONG_ERROR'

        details = details or {}
        if failed_ids:
            details['failed_ids'] = failed_ids
            details['failed_count'] = len(failed_ids)
        if errors:
            details['errors'] = errors
            details['error_count'] = len(errors)

        super().__init__(message, details, code)


class BulkDeleteError(BulkSongError):
    """Error bulk delete song."""
    default_message = "Bulk delete song gagal."

    def __init__(
        self,
        failed_ids: Optional[List[int]] = None,
        errors: Optional[List[Dict[str, Any]]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        details = details or {}
        details['operation'] = 'delete'
        super().__init__(failed_ids, errors, details)


class BulkUpdateError(BulkSongError):
    """Error bulk update song."""
    default_message = "Bulk update song gagal."

    def __init__(
        self,
        failed_ids: Optional[List[int]] = None,
        errors: Optional[List[Dict[str, Any]]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        details = details or {}
        details['operation'] = 'update'
        super().__init__(failed_ids, errors, details)


class BulkInsertError(BulkSongError):
    """Error bulk insert song."""
    default_message = "Bulk insert song gagal."

    def __init__(
        self,
        failed_items: Optional[List[Dict[str, Any]]] = None,
        errors: Optional[List[Dict[str, Any]]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        details = details or {}
        details['operation'] = 'insert'
        if failed_items:
            details['failed_items'] = failed_items
            details['failed_count'] = len(failed_items)
        super().__init__(None, errors, details)


class EmptySelectionError(SongException):
    """Tidak ada song yang dipilih."""
    default_message = "Tidak ada song yang dipilih."

    def __init__(
        self,
        details: Optional[Dict[str, Any]] = None
    ):
        message = "Tidak ada song yang dipilih untuk operasi ini"
        code = 'EMPTY_SELECTION'

        super().__init__(message, details, code)


class BulkValidationError(SongException):
    """Validasi bulk song gagal."""
    default_message = "Validasi bulk song gagal."

    def __init__(
        self,
        validation_errors: Dict[int, List[str]],
        details: Optional[Dict[str, Any]] = None
    ):
        message = f"Validasi bulk song gagal: {len(validation_errors)} error ditemukan"
        code = 'BULK_VALIDATION_ERROR'

        details = details or {}
        details['validation_errors'] = validation_errors
        details['error_count'] = len(validation_errors)

        super().__init__(message, details, code)


# =====================================================
# IMPORT ERRORS
# =====================================================

class SongImportError(SongException):
    """Error import song."""
    default_message = "Gagal mengimport song."

    def __init__(
        self,
        errors: Optional[List[Dict[str, Any]]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        message = "Gagal mengimport song"
        if errors:
            message += f": {len(errors)} error ditemukan"

        code = 'SONG_IMPORT_ERROR'

        details = details or {}
        if errors:
            details['errors'] = errors
            details['error_count'] = len(errors)

        super().__init__(message, details, code)


class InvalidImportFormatError(SongException):
    """Format import tidak valid."""
    default_message = "Format import tidak valid."

    def __init__(
        self,
        format_type: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if format_type:
            message = f"Format import '{format_type}' tidak didukung"
        else:
            message = self.default_message

        code = 'INVALID_IMPORT_FORMAT'

        details = details or {}
        if format_type:
            details['format_type'] = format_type

        super().__init__(message, details, code)


# =====================================================
# EXPORT ERRORS
# =====================================================

class SongExportError(SongException):
    """Error export song."""
    default_message = "Gagal mengexport song."

    def __init__(
        self,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal mengexport song: {reason}"
        else:
            message = self.default_message

        code = 'SONG_EXPORT_ERROR'

        details = details or {}
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


class InsufficientSongsError(SongException):
    """Jumlah song tidak mencukupi."""
    default_message = "Jumlah song tidak mencukupi untuk export."

    def __init__(
        self,
        required: int,
        available: int,
        details: Optional[Dict[str, Any]] = None
    ):
        message = f"Jumlah song tidak mencukupi: membutuhkan {required}, tersedia {available}"
        code = 'INSUFFICIENT_SONGS'

        details = details or {}
        details['required'] = required
        details['available'] = available

        super().__init__(message, details, code)


# =====================================================
# DATABASE ERRORS
# =====================================================

class SongDatabaseError(SongException):
    """Error database song."""
    default_message = "Terjadi kesalahan database."

    def __init__(
        self,
        operation: Optional[str] = None,
        error: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if operation:
            message = f"Kesalahan database saat {operation}"
        elif error:
            message = f"Kesalahan database: {error}"
        else:
            message = self.default_message

        code = 'SONG_DATABASE_ERROR'

        details = details or {}
        if operation:
            details['operation'] = operation
        if error:
            details['error'] = error

        super().__init__(message, details, code)


# =====================================================
# DUPLICATE SPECIFIC ERRORS
# =====================================================

class DuplicateCheckError(SongException):
    """Error saat memeriksa duplikat."""
    default_message = "Gagal memeriksa duplikat song."

    def __init__(
        self,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal memeriksa duplikat: {reason}"
        else:
            message = self.default_message

        code = 'DUPLICATE_CHECK_ERROR'

        details = details or {}
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def create_song_error_from_db_error(error: Exception) -> SongException:
    """
    Create appropriate song exception from database error.
    
    Args:
        error: Database error
        
    Returns:
        SongException instance
    """
    error_message = str(error).lower()

    if 'duplicate key' in error_message:
        if 'title' in error_message:
            return SongAlreadyExistsError(
                details={'db_error': str(error)}
            )
        elif 'artist_id' in error_message:
            return InvalidSongDataError(
                details={'db_error': str(error)}
            )
        else:
            return SongException(
                f"Duplicate record: {str(error)}",
                code='DB_DUPLICATE'
            )

    if 'not found' in error_message or 'does not exist' in error_message:
        return SongNotFoundError(
            details={'db_error': str(error)}
        )

    if 'connection' in error_message:
        return SongDatabaseError(
            error=str(error),
            details={'db_error': str(error)}
        )

    if 'foreign key' in error_message:
        if 'artist_id' in error_message:
            return ArtistNotFoundError(
                details={'db_error': str(error)}
            )
        elif 'channel_id' in error_message:
            return ChannelNotFoundError(
                details={'db_error': str(error)}
            )

    return SongDatabaseError(
        error=str(error),
        details={'db_error': str(error)}
    )


def create_bulk_error_from_results(
    action: str,
    total: int,
    success_count: int,
    failed_count: int
) -> Optional[SongException]:
    """
    Create bulk error if there were failures.
    
    Args:
        action: Action name (delete, update, insert)
        total: Total items processed
        success_count: Successful items
        failed_count: Failed items
        
    Returns:
        SongException if there were failures, None otherwise
    """
    if failed_count == 0:
        return None

    if action == 'delete':
        return BulkDeleteError(
            details={
                'total': total,
                'success_count': success_count,
                'failed_count': failed_count,
            }
        )
    elif action == 'update':
        return BulkUpdateError(
            details={
                'total': total,
                'success_count': success_count,
                'failed_count': failed_count,
            }
        )
    elif action == 'insert':
        return BulkInsertError(
            details={
                'total': total,
                'success_count': success_count,
                'failed_count': failed_count,
            }
        )
    else:
        return SongException(
            f"Bulk operation partially failed: {failed_count} of {total} failed",
            details={
                'action': action,
                'total': total,
                'success_count': success_count,
                'failed_count': failed_count,
            }
        )


# =====================================================
# EXPORT
# =====================================================

__all__ = [
    # Base
    'SongException',
    
    # Not Found
    'SongNotFoundError',
    'SongsNotFoundError',
    'ArtistNotFoundError',
    'ChannelNotFoundError',
    
    # Duplicate
    'SongAlreadyExistsError',
    'SongTitleConflictError',
    
    # Validation
    'InvalidSongTitleError',
    'InvalidSongStatusError',
    'InvalidSongDataError',
    'InvalidReleaseDateError',
    
    # Delete
    'SongDeleteError',
    
    # Bulk
    'BulkSongError',
    'BulkDeleteError',
    'BulkUpdateError',
    'BulkInsertError',
    'EmptySelectionError',
    'BulkValidationError',
    
    # Import
    'SongImportError',
    'InvalidImportFormatError',
    
    # Export
    'SongExportError',
    'InsufficientSongsError',
    
    # Database
    'SongDatabaseError',
    
    # Duplicate Check
    'DuplicateCheckError',
    
    # Helpers
    'create_song_error_from_db_error',
    'create_bulk_error_from_results',
]