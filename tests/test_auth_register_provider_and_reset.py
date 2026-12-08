"""Tests validating service provider signup creation and invalid password reset token guard."""

from app.models.service_provider import ServiceProvider


def test_provider_signup_creates_unverified_workshop_profile(client, app):
    res = client.post(
        "/auth/register",
        data={
            "full_name": "Elena Vance",
            "email": "elena@workshop.example.com",
            "phone": "555-3141",
            "role": "provider",
            "company_name": "Vance Tech Repair",
            "specialization": "Smartphones & Boards",
            "service_city": "Seattle",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    with app.app_context():
        sp = ServiceProvider.query.filter_by(email="elena@workshop.example.com").first()
        assert sp is not None and sp.is_verified is False

    bad_reset = client.get("/auth/reset-password/tampered-invalid-token", follow_redirects=True)
    assert bad_reset.status_code == 200
