"""Provider directory visibility and verification isolation tests."""

from app.models.service_provider import ServiceProvider
from extensions import db
from tests.conftest import login_as


def test_unverified_provider_hidden_from_customer_directory(client, app):
    with app.app_context():
        pending = ServiceProvider(
            company_name="Pending Workshop Hidden", contact_person="Pat",
            email="pending@example.com", phone="555-0001", is_verified=False,
        )
        db.session.add(pending)
        db.session.commit()
        pend_id = pending.id

    login_as(client, "customer@test.com", "secret123")
    assert client.get(f"/providers/{pend_id}").status_code == 403
    assert all(row["id"] != pend_id for row in client.get("/providers/api/list").get_json())
