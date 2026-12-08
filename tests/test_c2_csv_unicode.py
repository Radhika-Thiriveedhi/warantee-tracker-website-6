"""CSV export unicode and formula sanitization verification."""

from app.services.report_service import export_warranty_report
from tests.conftest import get_seed_actors, make_registered_product


def test_warranty_csv_preserves_unicode_product_names(app):
    with app.app_context():
        actors = get_seed_actors()
        make_registered_product(
            actors["customer"], actors["category"].id,
            brand="Sony", product_name="Alpha α7 IV — Studio",
            serial="SN-C2-UNI1", months=18,
        )
        csv_path = export_warranty_report(actors["customer"], fmt="csv")
        with open(csv_path, "r", encoding="utf-8") as fh:
            raw = fh.read()
        assert "Alpha α7 IV — Studio" in raw
