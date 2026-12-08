"""Integration tests covering profile editing, password change, and notification inbox routes."""

from tests.conftest import login_as


def test_profile_edit_password_change_and_notifications(client):
    login_as(client, "customer@test.com", "secret123")
    assert client.get("/profile/").status_code == 200
    assert client.get("/profile/edit").status_code == 200

    upd = client.post(
        "/profile/edit",
        data={"full_name": "Updated Customer", "phone": "555-8800", "city": "Denver", "preferred_contact": "email", "reminder_days_before": "21"},
        follow_redirects=True,
    )
    assert upd.status_code == 200 and b"Profile saved successfully" in upd.data

    bad_pw = client.post(
        "/profile/change-password",
        data={"current_password": "wrong", "new_password": "newpass123", "confirm_new_password": "newpass123"},
        follow_redirects=True,
    )
    assert b"Current password is incorrect" in bad_pw.data

    assert client.get("/notifications/").status_code == 200
    assert client.get("/notifications/unread-count").get_json()["unread"] >= 0
    assert client.post("/notifications/mark-all-read", follow_redirects=True).status_code == 200
