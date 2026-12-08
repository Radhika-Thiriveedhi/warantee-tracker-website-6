"""Claim submission, status history, edit, and cancellation tests."""

from datetime import date
from extensions import db
from app.models.claim import Claim
from app.models.product_category import ProductCategory
from app.models.user import User
from app.services.product_service import register_product_with_warranty
from tests.conftest import login_as


def test_submit_edit_and_cancel_claim(client, app):
    with app.app_context():
        customer = User.query.filter_by(email="customer@test.com").first()
        cat = ProductCategory.query.first()
        prod = register_product_with_warranty(
            customer=customer,
            category_id=cat.id,
            product_name="MacBook Pro 14",
            brand="Apple",
            model_number="MX2H3",
            serial_number="APL-CLM-01",
            purchase_date=date.today(),
            warranty_duration_months=12,
        )
        pid = prod.id

    login_as(client, "customer@test.com", "secret123")
    res = client.post(
        "/claims/submit",
        data={
            "registered_product_id": pid,
            "claim_type": "Repair",
            "issue_category": "Display / Screen",
            "issue_title": "Vertical green line on Retina display",
            "issue_description": "Thin vertical display artifact appears on cold boot and persists.",
            "priority": "High",
            "preferred_provider_id": 0,
        },
        follow_redirects=True,
    )
    assert res.status_code == 200

    with app.app_context():
        claim = Claim.query.filter_by(registered_product_id=pid).first()
        assert claim is not None
        assert claim.status == "Submitted"
        assert claim.assigned_provider_id is not None
        assert len(claim.status_history) == 1
        cid = claim.id

    # Edit while Submitted
    edit = client.post(
        f"/claims/{cid}/edit",
        data={
            "claim_type": "Repair",
            "issue_category": "Display / Screen",
            "issue_title": "Vertical display line on screen",
            "issue_description": "Persists after SMC/NVRAM reset and safe boot diagnostics.",
            "priority": "Urgent",
        },
        follow_redirects=True,
    )
    assert edit.status_code == 200
    assert b"Vertical display line on screen" in edit.data

    # History page
    assert client.get(f"/claims/{cid}/history").status_code == 200

    # Cancel claim
    cancel = client.post(f"/claims/{cid}/cancel", follow_redirects=True)
    assert cancel.status_code == 200
    with app.app_context():
        refreshed = db.session.get(Claim, cid)
        assert refreshed.status == "Cancelled"
