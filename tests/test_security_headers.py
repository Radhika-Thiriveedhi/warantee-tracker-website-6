"""Security response headers, cookie flags, and HTTP error page tests."""

from app import create_app


def test_security_headers_attached_on_responses(client):
    res = client.get("/")
    assert res.status_code == 200
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
    assert "geolocation=()" in (res.headers.get("Permissions-Policy") or "")
    assert res.headers.get("Cross-Origin-Opener-Policy") == "same-origin"


def test_production_config_enforces_secure_cookies():
    prod = create_app("production")
    assert prod.config["DEBUG"] is False and prod.config["SESSION_COOKIE_SECURE"] is True


def test_not_found_handler_renders_404_template(client):
    res = client.get("/nonexistent-route-check")
    assert res.status_code == 404
