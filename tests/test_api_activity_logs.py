"""Tests for paginated admin activity logs JSON API endpoint."""

from app.services.notification_service import log_activity
from tests.conftest import get_seed_actors, login_as


def test_admin_api_activity_logs_pagination_and_role_guard(client, app):
    with app.app_context():
        aid = get_seed_actors()["admin"].id
        for i in range(5):
            log_activity(aid, "PAGINATION_CHECK", "System", i, f"Entry {i}", commit=True)

    login_as(client, "customer@test.com", "secret123")
    assert client.get("/admin/api/activity-logs").status_code == 403
    login_as(client, "admin@test.com", "admin123")
    res = client.get("/admin/api/activity-logs?action=PAGINATION_CHECK&per_page=2&page=1")
    assert res.status_code == 200
    data = res.get_json()
    assert data["total"] == 5 and len(data["items"]) == 2 and data["total_pages"] == 3
