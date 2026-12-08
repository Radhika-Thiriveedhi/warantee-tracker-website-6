"""Service record creation and linked claim resolution tests."""

from datetime import date
from extensions import db
from app.models.claim import Claim
from app.models.product_category import ProductCategory
from app.models.service_provider import ServiceProvider
from app.models.service_record import ServiceRecord
from app.models.user import User
from app.services.claim_service import submit_claim
from app.services.product_service import register_product_with_warranty
from tests.conftest import login_as


def test_add_service_record_resolves_claim(client, app):
    with app.app_context():
        customer = User.query.filter_by(email="customer@test.com").first()
        cat = ProductCategory.query.first()
        sp = ServiceProvider.query.first()
        prod = register_product_with_warranty(
            customer=customer,
            category_id=cat.id,
            product_name="ThinkBook 16",
            brand="Lenovo",
            model_number="TB16",
            serial_number="LEN-SRV-02",
            purchase_date=date.today(),
            warranty_duration_months=12,
        )
        claim = submit_claim(
            customer=customer,
            registered_product=prod,
            claim_type="Repair",
            issue_category="Hardware Failure",
            issue_title="Cooling fan rattling noise",
            issue_description="Loud bearing rattle whenever fan RPM exceeds 2500.",
            preferred_provider_id=sp.id,
        )
        pid = prod.id
        cid = claim.id

    login_as(client, "provider@test.com", "secret123")
    res = client.post(
        "/service-history/add",
        data={
            "registered_product_id": pid,
            "claim_id": cid,
            "service_date": date.today().isoformat(),
            "service_type": "Warranty Repair",
            "technician_name": "Test Technician",
            "diagnosis": "Worn fan sleeve bearing.",
            "work_performed": "Replaced thermal fan assembly and applied fresh paste.",
            "parts_replaced": "OEM Fan Module",
            "labor_cost": "75.00",
            "parts_cost": "45.00",
            "covered_by_warranty": "y",
            "warranty_on_repair_days": 90,
            "completion_notes": "Acoustic test passed silently.",
            "mark_claim_resolved": "1",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200

    with app.app_context():
        sr = ServiceRecord.query.filter_by(claim_id=cid).first()
        assert sr is not None
        assert sr.total_cost == 120.0
        assert db.session.get(Claim, cid).status == "Resolved"

    # Customer can see service history
    client.get("/auth/logout")
    login_as(client, "customer@test.com", "secret123")
    hist = client.get("/service-history/")
    assert hist.status_code == 200
    assert b"OEM Fan Module" in hist.data
