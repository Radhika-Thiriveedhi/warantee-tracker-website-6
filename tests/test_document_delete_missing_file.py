"""Tests ensuring missing physical files return safe errors without crashing server routes."""

from app.models.document import Document
from extensions import db
from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_missing_physical_document_file_handled_gracefully(client, app):
    with app.app_context():
        actors = get_seed_actors()
        p = make_registered_product(actors["customer"], actors["category"].id, serial="SN-MISS-1")
        ghost = Document(
            registered_product_id=p.id,
            uploaded_by_id=actors["customer"].id,
            document_type="Invoice",
            title="Ghost Record",
            original_filename="missing.pdf",
            stored_filename="missing.pdf",
            file_path="invoices/does-not-exist.pdf",
            file_size_bytes=128,
            mime_type="application/pdf",
        )
        db.session.add(ghost)
        db.session.commit()
        gid = ghost.id

    login_as(client, "customer@test.com", "secret123")
    assert client.get(f"/documents/{gid}/preview").status_code == 404
    dl = client.get(f"/documents/{gid}/download", follow_redirects=True)
    assert dl.status_code == 200 and b"could not be found" in dl.data
