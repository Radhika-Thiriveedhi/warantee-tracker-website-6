"""Unit tests validating analytics asset totals and warranty-covered savings math."""

from datetime import date
from app.services.report_service import build_analytics_summary
from app.services.service_history_service import add_service_record
from tests.conftest import get_seed_actors, make_registered_product


def test_analytics_computes_savings_and_asset_totals(app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-ANL-1")
        add_service_record(prod, actors["provider_user"], date.today(), "Warranty Repair", "Power board", "Replaced FET", labor_cost=80.0, parts_cost=40.0, covered_by_warranty=True)
        add_service_record(prod, actors["provider_user"], date.today(), "Maintenance", "Cleaning", "Thermal paste", labor_cost=30.0, parts_cost=10.0, covered_by_warranty=False)
        summary = build_analytics_summary(actors["customer"])
        assert summary["total_services"] == 2
        assert summary["total_service_cost"] == 160.0
        assert summary["warranty_covered_savings"] == 120.0
