"""
Channel Blacklist Repository

Repository layer untuk operasi database channel_blacklists.
"""

from typing import List, Dict, Any, Optional, Tuple
from app.core.database import get_dict_cursor


class ChannelBlacklistRepository:
    """Repository untuk channel blacklists."""
    
    @staticmethod
    def get_all(cursor) -> List[Dict[str, Any]]:
        """
        Get all blacklisted channels with channel info.
        
        Args:
            cursor: Database cursor
            
        Returns:
            List of blacklisted channels
        """
        cursor.execute("""
            SELECT
                b.id,
                b.created_at,
                c.id AS channel_id,
                c.name AS channel_name
            FROM channel_blacklists b
            JOIN channels c ON b.channel_id = c.id
            ORDER BY c.name
        """)
        return cursor.fetchall()
    
    @staticmethod
    def get_available_channels(cursor) -> List[Dict[str, Any]]:
        """
        Get channels that are not blacklisted.
        
        Args:
            cursor: Database cursor
            
        Returns:
            List of available channels
        """
        cursor.execute("""
            SELECT id, name
            FROM channels
            WHERE id NOT IN (
                SELECT channel_id
                FROM channel_blacklists
            )
            ORDER BY name
        """)
        return cursor.fetchall()
    
    @staticmethod
    def get_by_id(cursor, blacklist_id: int) -> Optional[Dict[str, Any]]:
        """
        Get blacklist entry by ID.
        
        Args:
            cursor: Database cursor
            blacklist_id: Blacklist ID
            
        Returns:
            Blacklist entry or None
        """
        cursor.execute(
            "SELECT * FROM channel_blacklists WHERE id = %s",
            (blacklist_id,)
        )
        return cursor.fetchone()
    
    @staticmethod
    def get_by_channel_id(cursor, channel_id: int) -> Optional[Dict[str, Any]]:
        """
        Get blacklist entry by channel ID.
        
        Args:
            cursor: Database cursor
            channel_id: Channel ID
            
        Returns:
            Blacklist entry or None
        """
        cursor.execute(
            "SELECT * FROM channel_blacklists WHERE channel_id = %s",
            (channel_id,)
        )
        return cursor.fetchone()
    
    @staticmethod
    def create(cursor, channel_id: int) -> int:
        """
        Create a new blacklist entry.
        
        Args:
            cursor: Database cursor
            channel_id: Channel ID to blacklist
            
        Returns:
            ID of created entry
            
        Raises:
            Exception: If creation fails
        """
        cursor.execute("""
            INSERT INTO channel_blacklists (channel_id)
            VALUES (%s)
            ON CONFLICT (channel_id) DO NOTHING
            RETURNING id
        """, (channel_id,))
        
        result = cursor.fetchone()
        return result['id'] if result else None
    
    @staticmethod
    def delete(cursor, blacklist_id: int) -> bool:
        """
        Delete a blacklist entry.
        
        Args:
            cursor: Database cursor
            blacklist_id: Blacklist ID
            
        Returns:
            True if deleted, False otherwise
        """
        cursor.execute(
            "DELETE FROM channel_blacklists WHERE id = %s RETURNING id",
            (blacklist_id,)
        )
        return cursor.fetchone() is not None
    
    @staticmethod
    def delete_by_channel_id(cursor, channel_id: int) -> bool:
        """
        Delete blacklist entry by channel ID.
        
        Args:
            cursor: Database cursor
            channel_id: Channel ID
            
        Returns:
            True if deleted, False otherwise
        """
        cursor.execute(
            "DELETE FROM channel_blacklists WHERE channel_id = %s RETURNING id",
            (channel_id,)
        )
        return cursor.fetchone() is not None
    
    @staticmethod
    def exists(cursor, channel_id: int) -> bool:
        """
        Check if a channel is blacklisted.
        
        Args:
            cursor: Database cursor
            channel_id: Channel ID
            
        Returns:
            True if blacklisted, False otherwise
        """
        cursor.execute(
            "SELECT 1 FROM channel_blacklists WHERE channel_id = %s",
            (channel_id,)
        )
        return cursor.fetchone() is not None