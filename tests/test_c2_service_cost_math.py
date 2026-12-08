"""Service record labor + parts cost computation tests."""

from datetime import date
from app.services.service_history_service import add_service_record
from tests.conftest import get_seed_actors, make_registered_product


def test_service_record_total_cost_equals_labor_plus_parts(app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-C2-SRV1")
        rec = add_service_record(
            prod, actors["provider_user"], date.today(), "Calibration",
            "Color drift detected", "Recalibrated panel LUT", labor_cost=65.5, parts_cost=24.5,
        )
        assert rec.total_cost == 90.0
