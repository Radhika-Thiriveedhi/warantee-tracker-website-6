"""Security tests ensuring exported CSV reports escape spreadsheet formula payloads."""

from datetime import date
from app.services.report_service import export_claim_report
from app.services.claim_service import submit_claim
from tests.conftest import get_seed_actors, make_registered_product


def test_csv_export_neutralizes_formula_injection(app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-CSV-SEC")
        submit_claim(
            customer=actors["customer"],
            registered_product=prod,
            claim_type="Repair",
            issue_category="Other",
            issue_title="=HYPERLINK(\"http://bad\", \"Click\")",
            issue_description="Testing CSV injection resistance during export.",
        )
        path = export_claim_report(actors["customer"], fmt="csv")
        with open(path, "r", encoding="utf-8") as fh:
            content = fh.read()
        assert "'=HYPERLINK" in content
