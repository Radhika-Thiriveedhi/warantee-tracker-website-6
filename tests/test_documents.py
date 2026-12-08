"""Document upload, download, preview, and access control tests."""

import io
from app.models.document import Document
from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_document_upload_download_and_rbac(client, app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, brand="LG", product_name="OLED Monitor", serial="LG-DOC-99", months=12)
        pid = prod.id

    login_as(client, "customer@test.com", "secret123")
    up = client.post(
        "/documents/upload",
        data={
            "registered_product_id": pid,
            "claim_id": 0,
            "document_type": "Warranty Certificate",
            "title": "LG Official Certificate",
            "file": (io.BytesIO(b"PDF-CERT-DATA"), "certificate.pdf"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert up.status_code == 200

    with app.app_context():
        doc = Document.query.filter_by(title="LG Official Certificate").first()
        assert doc is not None
        did = doc.id

    dl = client.get(f"/documents/{did}/download")
    assert dl.status_code == 200
    assert b"PDF-CERT-DATA" in dl.data

    # Other customer blocked
    client.get("/auth/logout")
    login_as(client, "other@test.com", "secret123")
    assert client.get(f"/documents/{did}/download").status_code == 403
