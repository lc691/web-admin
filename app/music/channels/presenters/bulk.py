"""
Bulk Presenter

Presenter untuk operasi bulk channel.
"""

from typing import Any, Dict
from datetime import datetime

from app.music.channels.presenters.base import BasePresenter


class BulkPresenter(BasePresenter):
    """
    Presenter untuk bulk operations channel.
    """
    
    @classmethod
    def bulk_delete_response(
        cls,
        result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Format response for bulk delete operation.
        
        Args:
            result: Result from bulk delete
            
        Returns:
            Formatted response for UI
        """
        return {
            "success": result.get('success', False),
            "message": result.get('message', ''),
            "data": result.get('data', {}),
            "action": "bulk_delete",
            "timestamp": datetime.now().isoformat(),
        }
    
    @classmethod
    def bulk_vermuk_response(
        cls,
        result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Format response for bulk vermuk update.
        
        Args:
            result: Result from bulk vermuk update
            
        Returns:
            Formatted response for UI
        """
        return {
            "success": result.get('success', False),
            "message": result.get('message', ''),
            "data": result.get('data', {}),
            "action": "bulk_vermuk",
            "timestamp": datetime.now().isoformat(),
        }