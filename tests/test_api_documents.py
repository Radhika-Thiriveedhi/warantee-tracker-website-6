import io
from app.services.document_service import store_document
from werkzeug.datastructures import FileStorage
from tests.conftest import get_seed_actors, login_as, make_registered_product

def test_documents_api_list_scoped(client, app):
    with app.app_context():
        actors = get_seed_actors()
        p1 = make_registered_product(actors["customer"], actors["category"].id, serial="SN-DOC-API1")
        p2 = make_registered_product(actors["other"], actors["category"].id, serial="SN-DOC-API2")
        f1 = FileStorage(stream=io.BytesIO(b"%PDF-1.4 mine"), filename="mine.pdf", content_type="application/pdf")
        f2 = FileStorage(stream=io.BytesIO(b"%PDF-1.4 other"), filename="other.pdf", content_type="application/pdf")
        store_document(p1, actors["customer"], f1, "Invoice", "My Invoice")
        store_document(p2, actors["other"], f2, "Invoice", "Other Invoice")
    login_as(client, "customer@test.com", "secret123")
    titles = [d["title"] for d in client.get("/documents/api/list").get_json()]
    assert titles == ["My Invoice"]
