"""Unit tests for in-app notification state transitions and audit logging."""

from app.models.activity_log import ActivityLog
from app.services.notification_service import create_notification, log_activity, mark_all_notifications_read, mark_notification_read
from tests.conftest import get_seed_actors


def test_notification_lifecycle_and_activity_logs(app):
    with app.app_context():
        actors = get_seed_actors()
        uid = actors["customer"].id
        n1 = create_notification(uid, "Alert 1", "Body 1", commit=True)
        create_notification(uid, "Alert 2", "Body 2", commit=True)
        assert actors["customer"].unread_notifications_count == 2
        assert mark_notification_read(n1.id, actors["other"].id) is False
        assert mark_notification_read(n1.id, uid) is True
        assert mark_all_notifications_read(uid) == 1
        assert actors["customer"].unread_notifications_count == 0
        log_activity(uid, "CUSTOM_AUDIT", "User", uid, "Audit test entry", commit=True)
        assert ActivityLog.query.filter_by(action="CUSTOM_AUDIT").count() == 1
