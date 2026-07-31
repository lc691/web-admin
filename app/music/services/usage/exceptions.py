"""
Usage Exceptions - Complete Implementation
==========================================

Exception hierarchy untuk semua error yang terkait dengan Usage operations.
Menggunakan inheritance untuk memudahkan error handling dan logging.
"""

from typing import Any, Dict, List, Optional


# ==========================================================
# BASE EXCEPTION
# ==========================================================

class UsageException(Exception):
    """
    Base Exception untuk Usage module.
    """

    default_message = "Terjadi kesalahan pada Usage."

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


# ==========================================================
# NOT FOUND ERRORS
# ==========================================================

class UsageNotFoundError(UsageException):
    """Usage tidak ditemukan."""
    default_message = "Usage tidak ditemukan."

    def __init__(
        self,
        day: Optional[int] = None,
        mode: Optional[str] = None,
        batch_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if day and mode:
            message = f"Usage untuk day {day} dengan mode '{mode}' tidak ditemukan"
            code = 'USAGE_NOT_FOUND_BY_DAY_MODE'
        elif batch_id:
            message = f"Usage batch dengan ID {batch_id} tidak ditemukan"
            code = 'USAGE_NOT_FOUND_BY_BATCH_ID'
        elif day:
            message = f"Usage untuk day {day} tidak ditemukan"
            code = 'USAGE_NOT_FOUND_BY_DAY'
        else:
            message = self.default_message
            code = 'USAGE_NOT_FOUND'

        details = details or {}
        if day:
            details['day'] = day
        if mode:
            details['mode'] = mode
        if batch_id:
            details['batch_id'] = batch_id

        super().__init__(message, details, code)


class BatchNotFoundError(UsageException):
    """Batch usage tidak ditemukan."""
    default_message = "Batch usage tidak ditemukan."

    def __init__(
        self,
        batch_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if batch_id:
            message = f"Batch usage dengan ID {batch_id} tidak ditemukan"
            code = 'BATCH_NOT_FOUND'
        else:
            message = self.default_message
            code = 'BATCH_NOT_FOUND'

        details = details or {}
        if batch_id:
            details['batch_id'] = batch_id

        super().__init__(message, details, code)


class SongNotFoundInUsageError(UsageException):
    """Song tidak ditemukan dalam usage."""
    default_message = "Song tidak ditemukan dalam usage."

    def __init__(
        self,
        song_id: Optional[int] = None,
        batch_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if song_id and batch_id:
            message = f"Song dengan ID {song_id} tidak ditemukan dalam batch {batch_id}"
            code = 'SONG_NOT_FOUND_IN_USAGE'
        elif song_id:
            message = f"Song dengan ID {song_id} tidak ditemukan dalam usage"
            code = 'SONG_NOT_FOUND_IN_USAGE'
        else:
            message = self.default_message
            code = 'SONG_NOT_FOUND_IN_USAGE'

        details = details or {}
        if song_id:
            details['song_id'] = song_id
        if batch_id:
            details['batch_id'] = batch_id

        super().__init__(message, details, code)


# ==========================================================
# VALIDATION ERRORS
# ==========================================================

class UsageValidationError(UsageException):
    """Validasi usage gagal."""
    default_message = "Validasi usage gagal."

    def __init__(
        self,
        errors: Optional[Dict[str, str]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        message = "Validasi usage gagal. Periksa parameter yang salah."
        code = 'USAGE_VALIDATION_ERROR'

        details = details or {}
        if errors:
            details['errors'] = errors
            details['error_count'] = len(errors)

        super().__init__(message, details, code)


class InvalidUsageModeError(UsageException):
    """Mode usage tidak valid."""
    default_message = "Mode usage tidak valid."

    def __init__(
        self,
        mode: Optional[str] = None,
        valid_modes: Optional[List[str]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if mode:
            message = f"Mode usage '{mode}' tidak valid"
        else:
            message = self.default_message

        if valid_modes:
            message += f". Mode yang valid: {', '.join(valid_modes)}"

        code = 'INVALID_USAGE_MODE'

        details = details or {}
        if mode:
            details['mode'] = mode
        if valid_modes:
            details['valid_modes'] = valid_modes

        super().__init__(message, details, code)


class InvalidBatchIdError(UsageException):
    """Batch ID tidak valid."""
    default_message = "Batch ID tidak valid."

    def __init__(
        self,
        batch_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if batch_id is not None:
            message = f"Batch ID '{batch_id}' tidak valid"
        else:
            message = self.default_message

        code = 'INVALID_BATCH_ID'

        details = details or {}
        if batch_id is not None:
            details['batch_id'] = batch_id

        super().__init__(message, details, code)


class InvalidDayError(UsageException):
    """Day tidak valid."""
    default_message = "Day tidak valid."

    def __init__(
        self,
        day: Optional[int] = None,
        min_day: int = 1,
        details: Optional[Dict[str, Any]] = None
    ):
        if day is not None:
            message = f"Day '{day}' tidak valid. Day harus >= {min_day}"
        else:
            message = self.default_message

        code = 'INVALID_DAY'

        details = details or {}
        if day is not None:
            details['day'] = day
        details['min_day'] = min_day

        super().__init__(message, details, code)


# ==========================================================
# BATCH ERRORS
# ==========================================================

class BatchCreateError(UsageException):
    """Gagal membuat batch usage."""
    default_message = "Gagal membuat batch usage."

    def __init__(
        self,
        day: Optional[int] = None,
        mode: Optional[str] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal membuat batch usage: {reason}"
        elif day and mode:
            message = f"Gagal membuat batch usage untuk day {day} mode '{mode}'"
        else:
            message = self.default_message

        code = 'BATCH_CREATE_ERROR'

        details = details or {}
        if day:
            details['day'] = day
        if mode:
            details['mode'] = mode
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


class BatchSaveError(UsageException):
    """Gagal menyimpan batch usage."""
    default_message = "Gagal menyimpan batch usage."

    def __init__(
        self,
        batch_id: Optional[int] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal menyimpan batch usage: {reason}"
        elif batch_id:
            message = f"Gagal menyimpan batch usage ID {batch_id}"
        else:
            message = self.default_message

        code = 'BATCH_SAVE_ERROR'

        details = details or {}
        if batch_id:
            details['batch_id'] = batch_id
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


class BatchDeleteError(UsageException):
    """Gagal menghapus batch usage."""
    default_message = "Gagal menghapus batch usage."

    def __init__(
        self,
        batch_id: Optional[int] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal menghapus batch usage: {reason}"
        elif batch_id:
            message = f"Gagal menghapus batch usage ID {batch_id}"
        else:
            message = self.default_message

        code = 'BATCH_DELETE_ERROR'

        details = details or {}
        if batch_id:
            details['batch_id'] = batch_id
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


class BatchUpdateError(UsageException):
    """Gagal mengupdate batch usage."""
    default_message = "Gagal mengupdate batch usage."

    def __init__(
        self,
        batch_id: Optional[int] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal mengupdate batch usage: {reason}"
        elif batch_id:
            message = f"Gagal mengupdate batch usage ID {batch_id}"
        else:
            message = self.default_message

        code = 'BATCH_UPDATE_ERROR'

        details = details or {}
        if batch_id:
            details['batch_id'] = batch_id
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


# ==========================================================
# USAGE SONG ERRORS
# ==========================================================

class UsageSongSaveError(UsageException):
    """Gagal menyimpan usage song."""
    default_message = "Gagal menyimpan usage song."

    def __init__(
        self,
        song_id: Optional[int] = None,
        batch_id: Optional[int] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal menyimpan usage song: {reason}"
        elif song_id and batch_id:
            message = f"Gagal menyimpan usage song {song_id} untuk batch {batch_id}"
        elif song_id:
            message = f"Gagal menyimpan usage song {song_id}"
        else:
            message = self.default_message

        code = 'USAGE_SONG_SAVE_ERROR'

        details = details or {}
        if song_id:
            details['song_id'] = song_id
        if batch_id:
            details['batch_id'] = batch_id
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


class UsageSongDeleteError(UsageException):
    """Gagal menghapus usage song."""
    default_message = "Gagal menghapus usage song."

    def __init__(
        self,
        song_id: Optional[int] = None,
        batch_id: Optional[int] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal menghapus usage song: {reason}"
        elif song_id and batch_id:
            message = f"Gagal menghapus usage song {song_id} dari batch {batch_id}"
        elif song_id:
            message = f"Gagal menghapus usage song {song_id}"
        else:
            message = self.default_message

        code = 'USAGE_SONG_DELETE_ERROR'

        details = details or {}
        if song_id:
            details['song_id'] = song_id
        if batch_id:
            details['batch_id'] = batch_id
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


# ==========================================================
# RESET ERRORS
# ==========================================================

class UsageResetError(UsageException):
    """Gagal mereset usage."""
    default_message = "Gagal mereset usage."

    def __init__(
        self,
        mode: Optional[str] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal mereset usage: {reason}"
        elif mode:
            message = f"Gagal mereset usage untuk mode '{mode}'"
        else:
            message = self.default_message

        code = 'USAGE_RESET_ERROR'

        details = details or {}
        if mode:
            details['mode'] = mode
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


class UsageResetPartialError(UsageException):
    """Reset usage sebagian berhasil."""
    default_message = "Reset usage sebagian berhasil."

    def __init__(
        self,
        mode: Optional[str] = None,
        deleted_count: int = 0,
        failed_count: int = 0,
        details: Optional[Dict[str, Any]] = None
    ):
        message = f"Reset usage sebagian berhasil: {deleted_count} dihapus, {failed_count} gagal"
        code = 'USAGE_RESET_PARTIAL_ERROR'

        details = details or {}
        if mode:
            details['mode'] = mode
        details['deleted_count'] = deleted_count
        details['failed_count'] = failed_count

        super().__init__(message, details, code)


# ==========================================================
# STATISTICS ERRORS
# ==========================================================

class UsageStatisticsError(UsageException):
    """Gagal mendapatkan statistik usage."""
    default_message = "Gagal mendapatkan statistik usage."

    def __init__(
        self,
        batch_id: Optional[int] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal mendapatkan statistik usage: {reason}"
        elif batch_id:
            message = f"Gagal mendapatkan statistik usage untuk batch {batch_id}"
        else:
            message = self.default_message

        code = 'USAGE_STATISTICS_ERROR'

        details = details or {}
        if batch_id:
            details['batch_id'] = batch_id
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


# ==========================================================
# DATABASE ERRORS
# ==========================================================

class UsageDatabaseError(UsageException):
    """Error database usage."""
    default_message = "Terjadi kesalahan database pada usage."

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

        code = 'USAGE_DATABASE_ERROR'

        details = details or {}
        if operation:
            details['operation'] = operation
        if error:
            details['error'] = error

        super().__init__(message, details, code)


# ==========================================================
# CONFLICT ERRORS
# ==========================================================

class UsageConflictError(UsageException):
    """Konflik pada usage."""
    default_message = "Terjadi konflik pada usage."

    def __init__(
        self,
        day: Optional[int] = None,
        mode: Optional[str] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Konflik pada usage: {reason}"
        elif day and mode:
            message = f"Konflik pada usage untuk day {day} mode '{mode}'"
        elif day:
            message = f"Konflik pada usage untuk day {day}"
        else:
            message = self.default_message

        code = 'USAGE_CONFLICT_ERROR'

        details = details or {}
        if day:
            details['day'] = day
        if mode:
            details['mode'] = mode
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


class UsageDuplicateError(UsageException):
    """Usage duplikat."""
    default_message = "Usage sudah ada."

    def __init__(
        self,
        day: Optional[int] = None,
        mode: Optional[str] = None,
        batch_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if day and mode:
            message = f"Usage untuk day {day} dengan mode '{mode}' sudah ada"
        elif batch_id:
            message = f"Usage batch {batch_id} sudah ada"
        else:
            message = self.default_message

        code = 'USAGE_DUPLICATE_ERROR'

        details = details or {}
        if day:
            details['day'] = day
        if mode:
            details['mode'] = mode
        if batch_id:
            details['batch_id'] = batch_id

        super().__init__(message, details, code)


# ==========================================================
# EXPORT ERRORS
# ==========================================================

class UsageExportError(UsageException):
    """Error export usage."""
    default_message = "Gagal mengexport usage."

    def __init__(
        self,
        day: Optional[int] = None,
        mode: Optional[str] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal mengexport usage: {reason}"
        elif day and mode:
            message = f"Gagal mengexport usage untuk day {day} mode '{mode}'"
        else:
            message = self.default_message

        code = 'USAGE_EXPORT_ERROR'

        details = details or {}
        if day:
            details['day'] = day
        if mode:
            details['mode'] = mode
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def create_usage_error_from_db_error(error: Exception) -> UsageException:
    """
    Create appropriate usage exception from database error.
    
    Args:
        error: Database error
        
    Returns:
        UsageException instance
    """
    error_message = str(error).lower()

    if 'duplicate key' in error_message:
        return UsageDuplicateError(
            details={'db_error': str(error)}
        )

    if 'not found' in error_message or 'does not exist' in error_message:
        return UsageNotFoundError(
            details={'db_error': str(error)}
        )

    if 'connection' in error_message:
        return UsageDatabaseError(
            error=str(error),
            details={'db_error': str(error)}
        )

    if 'foreign key' in error_message:
        return UsageDatabaseError(
            error=str(error),
            details={'db_error': str(error)}
        )

    return UsageDatabaseError(
        error=str(error),
        details={'db_error': str(error)}
    )


def create_usage_error_from_validation(
    errors: Dict[str, str],
) -> UsageValidationError:
    """
    Create usage validation error from errors dict.
    
    Args:
        errors: Validation errors dict
        
    Returns:
        UsageValidationError
    """
    return UsageValidationError(
        errors=errors,
        details={'validation_errors': errors}
    )


# ==========================================================
# EXPORT
# ==========================================================

__all__ = [
    # Base
    'UsageException',
    
    # Not Found
    'UsageNotFoundError',
    'BatchNotFoundError',
    'SongNotFoundInUsageError',
    
    # Validation
    'UsageValidationError',
    'InvalidUsageModeError',
    'InvalidBatchIdError',
    'InvalidDayError',
    
    # Batch
    'BatchCreateError',
    'BatchSaveError',
    'BatchDeleteError',
    'BatchUpdateError',
    
    # Usage Song
    'UsageSongSaveError',
    'UsageSongDeleteError',
    
    # Reset
    'UsageResetError',
    'UsageResetPartialError',
    
    # Statistics
    'UsageStatisticsError',
    
    # Database
    'UsageDatabaseError',
    
    # Conflict
    'UsageConflictError',
    'UsageDuplicateError',
    
    # Export
    'UsageExportError',
    
    # Helpers
    'create_usage_error_from_db_error',
    'create_usage_error_from_validation',
]