"""End-to-end integration test from product registration through warranty extension and claim closure."""

from datetime import date
from extensions import db
from app.models.claim import Claim
from app.models.service_record import ServiceRecord
from tests.conftest import login_as


def test_complete_product_warranty_claim_resolution_lifecycle(client, app):
    login_as(client, "customer@test.com", "secret123")
    reg = client.post(
        "/products/register",
        data={
            "category_id": "1",
            "product_name": "ThinkPad T14",
            "brand": "Lenovo",
            "model_number": "21ML",
            "serial_number": "SN-E2E-2026",
            "purchase_date": date.today().isoformat(),
            "purchase_price": "1150.00",
            "condition": "New",
            "warranty_type": "Manufacturer",
            "warranty_provider": "Lenovo Premier",
            "warranty_duration_months": "12",
        },
        follow_redirects=True,
    )
    assert reg.status_code == 200 and b"ThinkPad T14" in reg.data

    products_json = client.get("/products/api/list").get_json()
    pid = next(p["id"] for p in products_json if p["serial_number"] == "SN-E2E-2026")

    ext = client.post(
        f"/warranties/extend/{pid}",
        data={
            "registered_product_id": str(pid),
            "warranty_type": "Extended",
            "provider_name": "ClaimMate Protect+",
            "start_date": date.today().isoformat(),
            "duration_months": "24",
            "is_extended": "y",
        },
        follow_redirects=True,
    )
    assert ext.status_code == 200 and b"ClaimMate Protect+" in ext.data

    clm = client.post(
        "/claims/submit",
        data={
            "registered_product_id": str(pid),
            "claim_type": "Repair",
            "issue_category": "Battery / Power",
            "priority": "High",
            "issue_title": "USB-C PD charge controller fault",
            "issue_description": "Charging LED blinks orange and battery stays at 12% across adapters.",
            "preferred_provider_id": "0",
        },
        follow_redirects=True,
    )
    assert clm.status_code == 200 and b"submitted successfully" in clm.data

    with app.app_context():
        claim = Claim.query.filter_by(registered_product_id=pid).first()
        assert claim is not None
        cid = claim.id

    login_as(client, "provider@test.com", "secret123")
    resp_acc = client.post(f"/providers/claims/{cid}/respond", data={"decision": "accept"}, follow_redirects=True)
    assert resp_acc.status_code == 200

    srv = client.post(
        f"/service-history/add?claim_id={cid}",
        data={
            "registered_product_id": str(pid),
            "claim_id": str(cid),
            "service_date": date.today().isoformat(),
            "service_type": "Warranty Repair",
            "diagnosis": "Defective PD controller IC verified under bench load",
            "work_performed": "Replaced USB-C charging controller IC and verified 65W PD charging",
            "parts_replaced": "PD-IC-981",
            "labor_cost": "75.0",
            "parts_cost": "45.0",
            "covered_by_warranty": "y",
            "warranty_on_repair_days": "90",
            "mark_claim_resolved": "1",
        },
        follow_redirects=True,
    )
    assert srv.status_code == 200
    with app.app_context():
        refreshed = db.session.get(Claim, cid)
        assert refreshed.status == "Resolved"
        assert ServiceRecord.query.filter_by(claim_id=cid).count() == 1
