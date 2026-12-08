"""Admin activity audit log filtering tests."""

from app.services.notification_service import log_activity
from tests.conftest import get_seed_actors, login_as


def test_activity_log_action_query_filter(client, app):
    with app.app_context():
        aid = get_seed_actors()["admin"].id
        log_activity(aid, "C2_AUDIT_MARKER", "System", aid, "Audit marker verification", commit=True)
    login_as(client, "admin@test.com", "admin123")
    res = client.get("/admin/activity-logs?action=C2_AUDIT")
    assert res.status_code == 200 and b"Audit marker verification" in res.data
