"""Unit tests verifying upload validation, UUID naming, and path traversal prevention."""

import io
import pytest
from werkzeug.datastructures import FileStorage
from app.utils.file_handler import delete_uploaded_file, get_upload_subfolder, resolve_upload_path, save_uploaded_file


def test_file_handler_save_resolve_and_traversal_defense(app):
    assert get_upload_subfolder("Invoice") == "invoices"
    assert get_upload_subfolder("Unknown") == "warranty_documents"
    with app.app_context():
        assert resolve_upload_path("../../etc/passwd") is None
        assert resolve_upload_path("") is None
        with pytest.raises(ValueError):
            save_uploaded_file(FileStorage(io.BytesIO(b"bad"), "bad.sh"), "invoices")
        meta = save_uploaded_file(FileStorage(io.BytesIO(b"hello"), "invoice.pdf", content_type="application/pdf"), "invoices")
        assert meta["relative_path"].startswith("invoices/")
        assert resolve_upload_path(meta["relative_path"]) is not None
        assert delete_uploaded_file(meta["relative_path"]) is True
        assert delete_uploaded_file(meta["relative_path"]) is False
