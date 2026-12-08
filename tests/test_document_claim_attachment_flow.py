"""Integration test verifying attachments uploaded with claims store cleanly in vault."""

import io
from app.models.claim import Claim
from app.models.document import Document
from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_claim_submission_with_attachment_creates_vault_document(client, app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-ATT-1")
        pid = prod.id

    login_as(client, "customer@test.com", "secret123")
    res = client.post(
        "/claims/submit",
        data={
            "registered_product_id": str(pid),
            "claim_type": "Repair",
            "issue_category": "Physical / Accidental",
            "priority": "Medium",
            "issue_title": "Hinge alignment loose",
            "issue_description": "Right display hinge creaks cleanly when opened past 110 degrees.",
            "preferred_provider_id": "0",
            "attachment": (io.BytesIO(b"PNGFAKE"), "hinge.png"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert res.status_code == 200
    with app.app_context():
        c = Claim.query.filter_by(registered_product_id=pid).first()
        assert Document.query.filter_by(claim_id=c.id).count() == 1
