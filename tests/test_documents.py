"""Document upload, download, preview, and access control tests."""

from datetime import date
import io
from app.models.document import Document
from app.models.product_category import ProductCategory
from app.models.user import User
from app.services.product_service import register_product_with_warranty
from tests.conftest import login_as


def test_document_upload_download_and_rbac(client, app):
    with app.app_context():
        customer = User.query.filter_by(email="customer@test.com").first()
        cat = ProductCategory.query.first()
        prod = register_product_with_warranty(
            customer=customer,
            category_id=cat.id,
            product_name="OLED Monitor",
            brand="LG",
            model_number="27GR95QE",
            serial_number="LG-DOC-99",
            purchase_date=date.today(),
            warranty_duration_months=12,
        )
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
