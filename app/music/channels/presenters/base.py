"""
Base Presenter

Context dasar dan helper untuk semua presenter channel.
"""

from typing import Any, Dict, List
from datetime import datetime

from app.music.channels.schemas import ChannelResponse, ChannelDashboardStats


class BasePresenter:
    """
    Base presenter dengan konstanta dan helper dasar.
    """
    
    MODULE = "channels"
    ICON = "ti ti-brand-youtube"
    MODULE_NAME = "Channels"
    MODULE_DESCRIPTION = "Kelola akun SoundOn Channel"
    
    STATUS_COLORS = {
        'released': 'success',
        'unreleased': 'warning',
        'scheduled': 'info',
        'review': 'primary',
        'approved': 'success',
        'live': 'danger',
        'take_down': 'danger',
        'topic': 'info',
        'draft': 'secondary',
        'no_ads': 'dark',
    }
    
    STATUS_ICONS = {
        'released': 'fas fa-check-circle',
        'unreleased': 'fas fa-clock',
        'scheduled': 'fas fa-calendar-alt',
        'review': 'fas fa-eye',
        'approved': 'fas fa-check-double',
        'live': 'fas fa-broadcast',
        'take_down': 'fas fa-ban',
        'topic': 'fas fa-tag',
        'draft': 'fas fa-pen-fancy',
        'no_ads': 'fas fa-ad',
    }
    
    LEVEL_COLORS = {
        'Highly Active': 'success',
        'Active': 'primary',
        'Moderately Active': 'info',
        'Low Activity': 'warning',
        'Inactive': 'secondary',
    }
    
    @classmethod
    def base(cls) -> Dict[str, Any]:
        """
        Context dasar semua halaman Channel.
        
        Returns:
            Dict with base context
        """
        return {
            "module": cls.MODULE,
            "icon": cls.ICON,
            "module_name": cls.MODULE_NAME,
            "module_description": cls.MODULE_DESCRIPTION,
            "status_colors": cls.STATUS_COLORS,
            "status_icons": cls.STATUS_ICONS,
            "level_colors": cls.LEVEL_COLORS,
            "current_year": datetime.now().year,
        }
    
    @classmethod
    def with_breadcrumb(
        cls,
        context: Dict[str, Any],
        breadcrumb: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Add breadcrumb to context.
        
        Args:
            context: Base context
            breadcrumb: List of breadcrumb items
            
        Returns:
            Context with breadcrumb
        """
        context['breadcrumb'] = breadcrumb
        return context