"""Integration tests verifying notification unread filter and safe next-URL redirects."""

from app.services.notification_service import create_notification
from tests.conftest import get_seed_actors, login_as


def test_notification_unread_filter_and_read_redirect(client, app):
    with app.app_context():
        uid = get_seed_actors()["customer"].id
        notif = create_notification(uid, "Test Unread", "Verify filter", commit=True)
        nid = notif.id

    login_as(client, "customer@test.com", "secret123")
    res = client.get("/notifications/?unread=1")
    assert res.status_code == 200 and b"Test Unread" in res.data
    red = client.post(f"/notifications/{nid}/read", data={"next": "/warranties/"})
    assert red.status_code == 302 and "/warranties/" in red.headers["Location"]
