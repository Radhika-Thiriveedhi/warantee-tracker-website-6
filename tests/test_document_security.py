"""Integration security tests for document vault routes across all user roles."""

import io
from werkzeug.datastructures import FileStorage
from app.services.document_service import store_document
from tests.conftest import get_seed_actors, login_as, make_registered_product


def test_document_preview_and_delete_isolation(client, app):
    with app.app_context():
        actors = get_seed_actors()
        p = make_registered_product(actors["customer"], actors["category"].id, serial="SN-DSEC-1")
        doc = store_document(p, actors["customer"], FileStorage(io.BytesIO(b"secret receipt"), "r.pdf", content_type="application/pdf"), "Receipt", "Store Receipt")
        did = doc.id

    login_as(client, "other@test.com", "secret123")
    assert client.get(f"/documents/{did}").status_code == 403
    assert client.get(f"/documents/{did}/preview").status_code == 403
    assert client.post(f"/documents/{did}/delete").status_code == 403
    assert client.get("/documents/99999").status_code == 404

    login_as(client, "customer@test.com", "secret123")
    assert client.get(f"/documents/{did}/preview").status_code == 200
    assert client.post(f"/documents/{did}/delete", follow_redirects=True).status_code == 200
