"""In-app alert edge behavior tests."""

from app.services.notification_service import mark_all_notifications_read, mark_notification_read
from tests.conftest import get_seed_actors


def test_empty_inbox_read_and_nonexistent_id_guards(app):
    with app.app_context():
        uid = get_seed_actors()["other"].id
        assert mark_notification_read(888888, uid) is False
        assert mark_all_notifications_read(uid) == 0
