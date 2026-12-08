"""Notification and audit activity logging service."""

from flask import request
from extensions import db
from app.models.activity_log import ActivityLog
from app.models.notification import Notification


def create_notification(
    user_id: int,
    title: str,
    message: str,
    category: str = "system",
    link_url: str = "",
    commit: bool = False,
) -> Notification:
    """Create an in-app notification for a user."""
    notif = Notification(
        user_id=user_id,
        title=title,
        message=message,
        category=category,
        link_url=link_url,
    )
    db.session.add(notif)
    if commit:
        db.session.commit()
    return notif


def log_activity(
    user_id: int | None,
    action: str,
    entity_type: str,
    entity_id: int | None,
    description: str,
    commit: bool = False,
) -> ActivityLog:
    """Record a system audit trail event."""
    ip = ""
    try:
        ip = request.remote_addr or ""
    except RuntimeError:
        ip = ""

    entry = ActivityLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        description=description,
        ip_address=ip,
    )
    db.session.add(entry)
    if commit:
        db.session.commit()
    return entry


def mark_notification_read(notification_id: int, user_id: int) -> bool:
    notif = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
    if not notif:
        return False
    notif.is_read = True
    db.session.commit()
    return True


def mark_all_notifications_read(user_id: int) -> int:
    updated = (
        Notification.query.filter_by(user_id=user_id, is_read=False)
        .update({"is_read": True}, synchronize_session=False)
    )
    db.session.commit()
    return updated
