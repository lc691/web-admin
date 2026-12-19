"""Compatibility export for assignment status notifications."""

from app.portal_joki.modules.notifications.service import NotificationFeatureService


def notify_status_transition(penugasan_id: int, result) -> None:
    NotificationFeatureService.notify_status_transition(penugasan_id, result)


__all__ = ["notify_status_transition"]
