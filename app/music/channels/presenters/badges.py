"""
Badges Presenter

Presenter untuk status badge dan activity level.
"""

from typing import Any, Dict

from app.music.channels.presenters.base import BasePresenter


class BadgesPresenter(BasePresenter):
    """
    Presenter untuk status badges dan activity levels.
    """
    
    @classmethod
    def get_status_badge(cls, status: str) -> Dict[str, str]:
        """
        Get status badge configuration.
        
        Args:
            status: Status name
            
        Returns:
            Dict with color and icon
        """
        return {
            "color": cls.STATUS_COLORS.get(status, 'secondary'),
            "icon": cls.STATUS_ICONS.get(status, 'fas fa-circle'),
            "label": status.replace('_', ' ').title(),
        }
    
    @classmethod
    def get_activity_level_badge(cls, level: str) -> Dict[str, str]:
        """
        Get activity level badge configuration.
        
        Args:
            level: Activity level name
            
        Returns:
            Dict with color and label
        """
        return {
            "color": cls.LEVEL_COLORS.get(level, 'secondary'),
            "label": level,
        }