"""
Create Presenter

Presenter untuk halaman tambah channel.
"""

from typing import Any, Dict

from app.music.channels.presenters.base import BasePresenter


class CreatePresenter(BasePresenter):
    """
    Presenter untuk halaman create channel.
    """
    
    @classmethod
    def create(cls) -> Dict[str, Any]:
        """
        Presenter untuk halaman create channel.
        
        Returns:
            Context for create page
        """
        context = {
            **cls.base(),
            "page": "form",
            "mode": "create",
            "title": "Tambah Channel",
            "subtitle": "Tambahkan channel baru ke sistem",
            "channel": None,
            "is_edit": False,
            "form_action": "/admin/channels",
            "form_method": "POST",
            "button_text": "Simpan Channel",
        }
        
        # Add breadcrumb
        context = cls.with_breadcrumb(context, [
            {"label": "Dashboard", "url": "/admin/dashboard"},
            {"label": "Channels", "url": "/admin/channels"},
            {"label": "Tambah Channel", "url": "#", "active": True},
        ])
        
        return context