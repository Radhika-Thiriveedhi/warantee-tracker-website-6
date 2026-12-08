"""Document MIME detection and uppercase extension handling tests."""

import io
from werkzeug.datastructures import FileStorage
from app.services.document_service import remove_document, store_document
from app.utils.file_handler import resolve_upload_path
from tests.conftest import get_seed_actors, make_registered_product


def test_uppercase_image_stored_and_removed_cleanly(app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-C2-MIME")
        fs = FileStorage(stream=io.BytesIO(b"JPGDATA"), filename="RECEIPT_SCAN.JPG", content_type="image/jpeg")
        doc = store_document(prod, actors["customer"], fs, "Receipt", "Uppercase Receipt")
        assert doc.stored_filename.lower().endswith(".jpg")
        assert resolve_upload_path(doc.file_path) is not None
        remove_document(doc, actor_id=actors["customer"].id)
        assert resolve_upload_path(doc.file_path).lower().endswith(".jpg")
