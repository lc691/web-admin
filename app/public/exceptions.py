"""
Public Exceptions
=================

Custom exceptions untuk public module.
"""


class PublicException(Exception):
    """Base exception untuk public module."""
    pass


class ShowNotFoundError(PublicException):
    """Exception ketika show tidak ditemukan."""
    pass


class InvalidShowIdError(PublicException):
    """Exception ketika show_id tidak valid."""
    pass


class VIPPackageNotFoundError(PublicException):
    """Exception ketika paket VIP tidak ditemukan."""
    pass


class DatabaseError(PublicException):
    """Exception ketika terjadi error database."""
    pass


class ValidationError(PublicException):
    """Exception ketika validasi gagal."""
    pass
