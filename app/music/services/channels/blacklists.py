"""
Channel Blacklist Service

Service layer untuk business logic channel_blacklists.
"""

from typing import List, Dict, Any, Optional
from app.music.repositories.channels.blacklists import ChannelBlacklistRepository


class ChannelBlacklistService:
    """Service untuk channel blacklists."""
    
    @staticmethod
    def get_all(cursor) -> List[Dict[str, Any]]:
        """
        Get all blacklisted channels.
        
        Args:
            cursor: Database cursor
            
        Returns:
            List of blacklisted channels
        """
        return ChannelBlacklistRepository.get_all(cursor)
    
    @staticmethod
    def get_available_channels(cursor) -> List[Dict[str, Any]]:
        """
        Get channels that are not blacklisted.
        
        Args:
            cursor: Database cursor
            
        Returns:
            List of available channels
        """
        return ChannelBlacklistRepository.get_available_channels(cursor)
    
    @staticmethod
    def create(cursor, conn, channel_id: int) -> Dict[str, Any]:
        """
        Create a new blacklist entry.
        
        Args:
            cursor: Database cursor
            conn: Database connection
            channel_id: Channel ID to blacklist
            
        Returns:
            Created blacklist data
            
        Raises:
            ValueError: If channel not found or already blacklisted
            Exception: If creation fails
        """
        # Check if channel exists
        cursor.execute("SELECT id, name FROM channels WHERE id = %s", (channel_id,))
        channel = cursor.fetchone()
        if not channel:
            raise ValueError(f"Channel dengan ID {channel_id} tidak ditemukan")
        
        # Check if already blacklisted
        if ChannelBlacklistRepository.exists(cursor, channel_id):
            raise ValueError(f"Channel '{channel['name']}' sudah di-blacklist")
        
        # Create blacklist
        blacklist_id = ChannelBlacklistRepository.create(cursor, channel_id)
        
        return {
            "id": blacklist_id,
            "channel_id": channel_id,
            "channel_name": channel['name'],
            "message": f"Channel '{channel['name']}' berhasil diblacklist"
        }
    
    @staticmethod
    def delete(cursor, conn, blacklist_id: int) -> Dict[str, Any]:
        """
        Delete a blacklist entry.
        
        Args:
            cursor: Database cursor
            conn: Database connection
            blacklist_id: Blacklist ID
            
        Returns:
            Deletion result
            
        Raises:
            ValueError: If blacklist not found
            Exception: If deletion fails
        """
        # Get blacklist entry
        entry = ChannelBlacklistRepository.get_by_id(cursor, blacklist_id)
        if not entry:
            raise ValueError(f"Blacklist dengan ID {blacklist_id} tidak ditemukan")
        
        # Delete
        deleted = ChannelBlacklistRepository.delete(cursor, blacklist_id)
        
        return {
            "id": blacklist_id,
            "deleted": deleted,
            "message": "Channel berhasil diunblock"
        }