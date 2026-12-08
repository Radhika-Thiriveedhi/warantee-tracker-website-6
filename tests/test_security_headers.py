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


