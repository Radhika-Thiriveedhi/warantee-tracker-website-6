"""Integration tests for public landing/about/contact validation and logout behavior."""

from tests.conftest import login_as


def test_contact_validation_submission_and_logout(client):
    assert client.get("/about").status_code == 200
    assert client.get("/contact").status_code == 200
    bad = client.post("/contact", data={"name": "Aria", "email": "aria@example.com", "message": "hi"})
    assert bad.status_code == 200 and b"10+ characters" in bad.data
    good = client.post("/contact", data={"name": "Aria", "email": "aria@example.com", "topic": "Escalation", "message": "Requesting help with claim warranty window."}, follow_redirects=True)
    assert good.status_code == 200 and b"received your message" in good.data
    login_as(client, "customer@test.com", "secret123")
    out = client.get("/auth/logout", follow_redirects=True)
    assert out.status_code == 200
