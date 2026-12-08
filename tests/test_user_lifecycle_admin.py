"""Admin user activation toggle and self-demotion protection tests."""

from tests.conftest import get_seed_actors, login_as


def test_admin_cannot_demote_or_deactivate_self(client, app):
    with app.app_context():
        actors = get_seed_actors()
        admin_id = actors["admin"].id
        other_id = actors["other"].id

    login_as(client, "admin@test.com", "admin123")
    r1 = client.post(f"/admin/users/{admin_id}/toggle", follow_redirects=True)
    assert b"cannot deactivate your own" in r1.data
    r2 = client.post(f"/admin/users/{admin_id}/role", data={"role": "customer"}, follow_redirects=True)
    assert b"cannot remove your own admin privileges" in r2.data
    r3 = client.post(f"/admin/users/{other_id}/toggle", follow_redirects=True)
    assert b"deactivated" in r3.data
