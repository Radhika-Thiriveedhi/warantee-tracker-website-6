"""Unit tests verifying object-level RBAC guards across products, claims, and documents."""

import io
from werkzeug.datastructures import FileStorage
from app.services.claim_service import submit_claim
from app.services.document_service import store_document
from app.utils.permissions import (
    can_access_document, can_edit_product, can_update_claim, can_view_claim, can_view_product,
)
from tests.conftest import get_seed_actors, make_registered_product


def test_object_level_permissions_across_roles(app):
    with app.app_context():
        actors = get_seed_actors()
        prod = make_registered_product(actors["customer"], actors["category"].id, serial="SN-PERM-1")
        claim = submit_claim(actors["customer"], prod, "Repair", "Battery / Power", "Drain", "Battery drains in 20 minutes.")
        doc = store_document(prod, actors["customer"], FileStorage(io.BytesIO(b"pdf"), "a.pdf", content_type="application/pdf"), "Invoice", "Bill")
        assert can_view_product(actors["customer"], prod) is True
        assert can_view_product(actors["other"], prod) is False
        assert can_edit_product(actors["other"], prod) is False
        assert can_edit_product(actors["admin"], prod) is True
        assert can_view_claim(actors["provider_user"], claim) is True
        assert can_update_claim(actors["customer"], claim) is False
        assert can_update_claim(actors["provider_user"], claim) is True
        assert can_access_document(actors["other"], doc) is False
        assert can_access_document(actors["provider_user"], doc) is True
