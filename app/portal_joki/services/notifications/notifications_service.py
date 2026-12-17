"""Compatibility export; implementation lives in modules.notifications."""

from app.portal_joki.modules.notifications.service import (
    NotificationFeatureService,
    NotificationService,
)

__all__ = ["NotificationFeatureService", "NotificationService"]
