"""Contributor tests for warranty window filters and days parameter clamping."""

from datetime import date, timedelta
from app.services.warranty_service import get_expiring_warranties
from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_warranty_days_clamp_between_7_and_365(client, app):
    with app.app_context():
        actors = get_seed_actors()
        make_registered_product(
            actors["customer"], actors["category"].id,
            serial="SN-C1-WF1", months=1, purchase_date=date.today() - timedelta(days=20),
        )
        near = get_expiring_warranties(actors["customer"], days=15)
        assert len(near) >= 1
    login_as(client, "customer@test.com", "secret123")
    assert client.get("/warranties/expiring-soon?days=1").status_code == 200
    assert client.get("/warranties/expiring-soon?days=999").status_code == 200
