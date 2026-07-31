"""
Error Presenter

Presenter untuk halaman error channel.
"""

from typing import Any, Dict, Optional

from app.music.channels.presenters.base import BasePresenter


class ErrorPresenter(BasePresenter):
    """
    Presenter untuk error responses.
    """
    
    @classmethod
    def error(
        cls,
        message: str,
        status_code: int = 400,
        details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Format error response for UI.
        
        Args:
            message: Error message
            status_code: HTTP status code
            details: Error details
            
        Returns:
            Error context
        """
        return {
            **cls.base(),
            "error": True,
            "error_message": message,
            "status_code": status_code,
            "details": details or {},
            "page": "error",
            "title": "Error",
        }
    
    @classmethod
    def not_found(
        cls,
        message: str = "Channel tidak ditemukan"
    ) -> Dict[str, Any]:
        """
        Format 404 response for UI.
        
        Args:
            message: Error message
            
        Returns:
            404 error context
        """
        return cls.error(message, status_code=404)