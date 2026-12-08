"""Authentication, RBAC, and password reset tests."""

from app.models.user import User
from tests.conftest import login_as


def test_public_pages_and_health(client):
    assert client.get("/").status_code == 200
    assert client.get("/about").status_code == 200
    assert client.get("/contact").status_code == 200
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_register_and_duplicate_email_guard(client, app):
    res = client.post(
        "/auth/register",
        data={
            "full_name": "New Owner",
            "email": "newowner@test.com",
            "phone": "555-1212",
            "role": "customer",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    with app.app_context():
        assert User.query.filter_by(email="newowner@test.com").first() is not None

    client.get("/auth/logout")
    dup = client.post(
        "/auth/register",
        data={
            "full_name": "Duplicate Owner",
            "email": "newowner@test.com",
            "role": "customer",
            "password": "password123",
            "confirm_password": "password123",
        },
    )
    assert dup.status_code == 400


def test_invalid_login_and_role_guards(client):
    bad = client.post(
        "/auth/login",
        data={"email": "customer@test.com", "password": "wrong"},
    )
    assert bad.status_code == 401

    login_as(client, "customer@test.com", "secret123")
    assert client.get("/dashboard/customer").status_code == 200
    assert client.get("/dashboard/admin").status_code == 403
    assert client.get("/admin/users").status_code == 403


def test_password_reset_flow(client, app):
    res = client.post(
        "/auth/forgot-password",
        data={"email": "customer@test.com"},
        follow_redirects=True,
    )
    assert res.status_code == 200
    with app.app_context():
        user = User.query.filter_by(email="customer@test.com").first()
        token = user.reset_token
        assert token

    done = client.post(
        f"/auth/reset-password/{token}",
        data={"password": "newpass456", "confirm_password": "newpass456"},
        follow_redirects=True,
    )
    assert done.status_code == 200
    assert login_as(client, "customer@test.com", "newpass456").status_code == 200
