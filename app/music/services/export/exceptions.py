"""
Export Exceptions - Complete Implementation
===========================================

Exception hierarchy untuk semua error yang terkait dengan Export operations.
Menggunakan inheritance untuk memudahkan error handling dan logging.
"""

from typing import Any, Dict, List, Optional


# ==========================================================
# BASE EXCEPTION
# ==========================================================

class ExportException(Exception):
    """
    Base Exception untuk Export module.
    """

    default_message = "Terjadi kesalahan pada Export."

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

class ExportNotFoundError(ExportException):
    """Export tidak ditemukan."""
    default_message = "Export tidak ditemukan."

    def __init__(
        self,
        day: Optional[int] = None,
        mode: Optional[str] = None,
        batch_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if day and mode:
            message = f"Export untuk day {day} dengan mode '{mode}' tidak ditemukan"
            code = 'EXPORT_NOT_FOUND_BY_DAY_MODE'
        elif batch_id:
            message = f"Export batch dengan ID {batch_id} tidak ditemukan"
            code = 'EXPORT_NOT_FOUND_BY_BATCH_ID'
        elif day:
            message = f"Export untuk day {day} tidak ditemukan"
            code = 'EXPORT_NOT_FOUND_BY_DAY'
        else:
            message = self.default_message
            code = 'EXPORT_NOT_FOUND'

        details = details or {}
        if day:
            details['day'] = day
        if mode:
            details['mode'] = mode
        if batch_id:
            details['batch_id'] = batch_id

        super().__init__(message, details, code)


class BatchNotFoundError(ExportException):
    """Batch export tidak ditemukan."""
    default_message = "Batch export tidak ditemukan."

    def __init__(
        self,
        batch_id: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if batch_id:
            message = f"Batch export dengan ID {batch_id} tidak ditemukan"
            code = 'BATCH_NOT_FOUND'
        else:
            message = self.default_message
            code = 'BATCH_NOT_FOUND'

        details = details or {}
        if batch_id:
            details['batch_id'] = batch_id

        super().__init__(message, details, code)


# ==========================================================
# VALIDATION ERRORS
# ==========================================================

class ExportValidationError(ExportException):
    """Validasi export gagal."""
    default_message = "Validasi export gagal."

    def __init__(
        self,
        errors: Optional[Dict[str, str]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        message = "Validasi export gagal. Periksa parameter yang salah."
        code = 'EXPORT_VALIDATION_ERROR'

        details = details or {}
        if errors:
            details['errors'] = errors
            details['error_count'] = len(errors)

        super().__init__(message, details, code)


class InvalidExportModeError(ExportException):
    """Mode export tidak valid."""
    default_message = "Mode export tidak valid."

    def __init__(
        self,
        mode: Optional[str] = None,
        valid_modes: Optional[List[str]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if mode:
            message = f"Mode export '{mode}' tidak valid"
        else:
            message = self.default_message

        if valid_modes:
            message += f". Mode yang valid: {', '.join(valid_modes)}"

        code = 'INVALID_EXPORT_MODE'

        details = details or {}
        if mode:
            details['mode'] = mode
        if valid_modes:
            details['valid_modes'] = valid_modes

        super().__init__(message, details, code)


class InvalidTargetError(ExportException):
    """Target export tidak valid."""
    default_message = "Target export tidak valid."

    def __init__(
        self,
        target: Optional[int] = None,
        min_target: int = 1,
        max_target: int = 1000,
        details: Optional[Dict[str, Any]] = None
    ):
        if target is not None:
            message = f"Target '{target}' tidak valid. Target harus antara {min_target} dan {max_target}"
        else:
            message = self.default_message

        code = 'INVALID_TARGET'

        details = details or {}
        if target is not None:
            details['target'] = target
        details['min_target'] = min_target
        details['max_target'] = max_target

        super().__init__(message, details, code)


class InvalidDuplicateError(ExportException):
    """Duplikasi tidak valid."""
    default_message = "Duplikasi tidak valid."

    def __init__(
        self,
        duplicate: Optional[int] = None,
        min_duplicate: int = 1,
        max_duplicate: int = 20,
        details: Optional[Dict[str, Any]] = None
    ):
        if duplicate is not None:
            message = f"Duplikasi '{duplicate}' tidak valid. Duplikasi harus antara {min_duplicate} dan {max_duplicate}"
        else:
            message = self.default_message

        code = 'INVALID_DUPLICATE'

        details = details or {}
        if duplicate is not None:
            details['duplicate'] = duplicate
        details['min_duplicate'] = min_duplicate
        details['max_duplicate'] = max_duplicate

        super().__init__(message, details, code)


class InvalidChannelLimitError(ExportException):
    """Channel limit tidak valid."""
    default_message = "Channel limit tidak valid."

    def __init__(
        self,
        channel_limit: Optional[int] = None,
        min_limit: int = 1,
        details: Optional[Dict[str, Any]] = None
    ):
        if channel_limit is not None:
            message = f"Channel limit '{channel_limit}' tidak valid. Channel limit harus >= {min_limit}"
        else:
            message = self.default_message

        code = 'INVALID_CHANNEL_LIMIT'

        details = details or {}
        if channel_limit is not None:
            details['channel_limit'] = channel_limit
        details['min_limit'] = min_limit

        super().__init__(message, details, code)


class InvalidDayError(ExportException):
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
# INSUFFICIENT RESOURCES
# ==========================================================

class InsufficientSongsError(ExportException):
    """Jumlah lagu tidak mencukupi."""
    default_message = "Jumlah lagu tidak mencukupi untuk export."

    def __init__(
        self,
        required: int,
        available: int,
        details: Optional[Dict[str, Any]] = None
    ):
        message = f"Jumlah lagu tidak mencukupi: membutuhkan {required}, tersedia {available}"
        code = 'INSUFFICIENT_SONGS'

        details = details or {}
        details['required'] = required
        details['available'] = available
        details['shortage'] = required - available

        super().__init__(message, details, code)


class InsufficientUniqueSongsError(ExportException):
    """Jumlah lagu unik tidak mencukupi."""
    default_message = "Jumlah lagu unik tidak mencukupi untuk export."

    def __init__(
        self,
        required: int,
        available: int,
        details: Optional[Dict[str, Any]] = None
    ):
        message = f"Jumlah lagu unik tidak mencukupi: membutuhkan {required}, tersedia {available}"
        code = 'INSUFFICIENT_UNIQUE_SONGS'

        details = details or {}
        details['required'] = required
        details['available'] = available
        details['shortage'] = required - available

        super().__init__(message, details, code)


# ==========================================================
# BATCH ERRORS
# ==========================================================

class BatchCreateError(ExportException):
    """Gagal membuat batch export."""
    default_message = "Gagal membuat batch export."

    def __init__(
        self,
        day: Optional[int] = None,
        mode: Optional[str] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal membuat batch export: {reason}"
        elif day and mode:
            message = f"Gagal membuat batch export untuk day {day} mode '{mode}'"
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


class BatchSaveError(ExportException):
    """Gagal menyimpan batch export."""
    default_message = "Gagal menyimpan batch export."

    def __init__(
        self,
        batch_id: Optional[int] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal menyimpan batch export: {reason}"
        elif batch_id:
            message = f"Gagal menyimpan batch export ID {batch_id}"
        else:
            message = self.default_message

        code = 'BATCH_SAVE_ERROR'

        details = details or {}
        if batch_id:
            details['batch_id'] = batch_id
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


class BatchDeleteError(ExportException):
    """Gagal menghapus batch export."""
    default_message = "Gagal menghapus batch export."

    def __init__(
        self,
        batch_id: Optional[int] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal menghapus batch export: {reason}"
        elif batch_id:
            message = f"Gagal menghapus batch export ID {batch_id}"
        else:
            message = self.default_message

        code = 'BATCH_DELETE_ERROR'

        details = details or {}
        if batch_id:
            details['batch_id'] = batch_id
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


# ==========================================================
# FORMATTING ERRORS
# ==========================================================

class ExportFormattingError(ExportException):
    """Gagal memformat export."""
    default_message = "Gagal memformat export."

    def __init__(
        self,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal memformat export: {reason}"
        else:
            message = self.default_message

        code = 'EXPORT_FORMATTING_ERROR'

        details = details or {}
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


class InvalidFormatError(ExportException):
    """Format export tidak valid."""
    default_message = "Format export tidak valid."

    def __init__(
        self,
        format_type: Optional[str] = None,
        valid_formats: Optional[List[str]] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if format_type:
            message = f"Format export '{format_type}' tidak didukung"
        else:
            message = self.default_message

        if valid_formats:
            message += f". Format yang didukung: {', '.join(valid_formats)}"

        code = 'INVALID_FORMAT'

        details = details or {}
        if format_type:
            details['format_type'] = format_type
        if valid_formats:
            details['valid_formats'] = valid_formats

        super().__init__(message, details, code)


# ==========================================================
# DUPLICATE ERRORS
# ==========================================================

class ExportDuplicateError(ExportException):
    """Export duplikat."""
    default_message = "Export sudah ada."

    def __init__(
        self,
        day: Optional[int] = None,
        mode: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if day and mode:
            message = f"Export untuk day {day} dengan mode '{mode}' sudah ada"
        elif day:
            message = f"Export untuk day {day} sudah ada"
        else:
            message = self.default_message

        code = 'EXPORT_DUPLICATE'

        details = details or {}
        if day:
            details['day'] = day
        if mode:
            details['mode'] = mode

        super().__init__(message, details, code)


# ==========================================================
# RESET ERRORS
# ==========================================================

class ExportResetError(ExportException):
    """Gagal mereset export."""
    default_message = "Gagal mereset export."

    def __init__(
        self,
        mode: Optional[str] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal mereset export: {reason}"
        elif mode:
            message = f"Gagal mereset export untuk mode '{mode}'"
        else:
            message = self.default_message

        code = 'EXPORT_RESET_ERROR'

        details = details or {}
        if mode:
            details['mode'] = mode
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


# ==========================================================
# DATABASE ERRORS
# ==========================================================

class ExportDatabaseError(ExportException):
    """Error database export."""
    default_message = "Terjadi kesalahan database pada export."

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

        code = 'EXPORT_DATABASE_ERROR'

        details = details or {}
        if operation:
            details['operation'] = operation
        if error:
            details['error'] = error

        super().__init__(message, details, code)


# ==========================================================
# USAGE ERRORS
# ==========================================================

class UsageSaveError(ExportException):
    """Gagal menyimpan usage."""
    default_message = "Gagal menyimpan usage."

    def __init__(
        self,
        song_ids: Optional[List[int]] = None,
        reason: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if reason:
            message = f"Gagal menyimpan usage: {reason}"
        elif song_ids:
            message = f"Gagal menyimpan usage untuk {len(song_ids)} lagu"
        else:
            message = self.default_message

        code = 'USAGE_SAVE_ERROR'

        details = details or {}
        if song_ids:
            details['song_ids'] = song_ids
            details['count'] = len(song_ids)
        if reason:
            details['reason'] = reason

        super().__init__(message, details, code)


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def create_export_error_from_db_error(error: Exception) -> ExportException:
    """
    Create appropriate export exception from database error.
    
    Args:
        error: Database error
        
    Returns:
        ExportException instance
    """
    error_message = str(error).lower()

    if 'duplicate key' in error_message:
        return ExportDuplicateError(
            details={'db_error': str(error)}
        )

    if 'not found' in error_message or 'does not exist' in error_message:
        return ExportNotFoundError(
            details={'db_error': str(error)}
        )

    if 'connection' in error_message:
        return ExportDatabaseError(
            error=str(error),
            details={'db_error': str(error)}
        )

    if 'foreign key' in error_message:
        return ExportDatabaseError(
            error=str(error),
            details={'db_error': str(error)}
        )

    return ExportDatabaseError(
        error=str(error),
        details={'db_error': str(error)}
    )


def create_export_error_from_validation(
    errors: Dict[str, str],
) -> ExportValidationError:
    """
    Create export validation error from errors dict.
    
    Args:
        errors: Validation errors dict
        
    Returns:
        ExportValidationError
    """
    return ExportValidationError(
        errors=errors,
        details={'validation_errors': errors}
    )


# ==========================================================
# EXPORT
# ==========================================================

__all__ = [
    # Base
    'ExportException',
    
    # Not Found
    'ExportNotFoundError',
    'BatchNotFoundError',
    
    # Validation
    'ExportValidationError',
    'InvalidExportModeError',
    'InvalidTargetError',
    'InvalidDuplicateError',
    'InvalidChannelLimitError',
    'InvalidDayError',
    
    # Insufficient Resources
    'InsufficientSongsError',
    'InsufficientUniqueSongsError',
    
    # Batch
    'BatchCreateError',
    'BatchSaveError',
    'BatchDeleteError',
    
    # Formatting
    'ExportFormattingError',
    'InvalidFormatError',
    
    # Duplicate
    'ExportDuplicateError',
    
    # Reset
    'ExportResetError',
    
    # Database
    'ExportDatabaseError',
    
    # Usage
    'UsageSaveError',
    
    # Helpers
    'create_export_error_from_db_error',
    'create_export_error_from_validation',
]