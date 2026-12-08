"""Object-level permission checks and scoped entity lookup helpers across roles."""

from flask import abort
from extensions import db
from app.models.document import Document
from app.models.registered_product import RegisteredProduct
from app.models.claim import Claim
from app.models.service_provider import ServiceProvider
from app.utils.constants import ROLE_ADMIN, ROLE_CUSTOMER, ROLE_PROVIDER


def _has_party_access(user, owner_id: int, provider_check) -> bool:
    """Evaluate admin, customer owner, or provider access uniformly."""
    if not user or not getattr(user, "is_authenticated", False):
        return False
    if user.role == ROLE_ADMIN:
        return True
    if user.role == ROLE_CUSTOMER:
        return owner_id == user.id
    if user.role == ROLE_PROVIDER and user.service_provider:
        return bool(provider_check(user.service_provider.id))
    return False


def can_view_product(user, registered_product) -> bool:
    """Customer owns product, Admin views all, Provider views if assigned a claim."""
    return _has_party_access(
        user,
        registered_product.customer_id,
        lambda pid: any(c.assigned_provider_id == pid for c in registered_product.claims),
    )


def can_edit_product(user, registered_product) -> bool:
    """Owner customer or admin can edit/delete a registered product."""
    return _has_party_access(user, registered_product.customer_id, lambda _pid: False)


def can_view_claim(user, claim) -> bool:
    """Customer owner, assigned provider, or admin can view claim."""
    return _has_party_access(user, claim.customer_id, lambda pid: claim.assigned_provider_id == pid)


def can_update_claim(user, claim) -> bool:
    """Assigned provider or admin can process/update claim status."""
    if not user or not getattr(user, "is_authenticated", False):
        return False
    if user.role == ROLE_ADMIN:
        return True
    if user.role == ROLE_PROVIDER and user.service_provider:
        return claim.assigned_provider_id == user.service_provider.id
    return False


def can_access_document(user, document) -> bool:
    """Check whether user is authorized to view or download a stored document."""
    if not user or not getattr(user, "is_authenticated", False):
        return False
    if user.role == ROLE_ADMIN or document.uploaded_by_id == user.id:
        return True
    if document.registered_product and can_view_product(user, document.registered_product):
        return True
    if document.claim and can_view_claim(user, document.claim):
        return True
    return False


def get_document_or_404(doc_id: int, user) -> Document:
    """Fetch Document or abort 404/403 if inaccessible to user."""
    doc = db.session.get(Document, doc_id)
    if not doc:
        abort(404)
    if not can_access_document(user, doc):
        abort(403)
    return doc


def get_product_or_404(product_id: int, user, require_edit: bool = False) -> RegisteredProduct:
    """Fetch RegisteredProduct or abort 404/403 if caller lacks permission."""
    product = db.session.get(RegisteredProduct, product_id)
    if not product:
        abort(404)
    allowed = can_edit_product(user, product) if require_edit else can_view_product(user, product)
    if not allowed:
        abort(403)
    return product


def get_claim_or_404(claim_id: int, user, require_update: bool = False) -> Claim:
    """Fetch Claim or abort 404/403 based on caller access level."""
    claim = db.session.get(Claim, claim_id)
    if not claim:
        abort(404)
    allowed = can_update_claim(user, claim) if require_update else can_view_claim(user, claim)
    if not allowed:
        abort(403)
    return claim


def get_accessible_products_for_user(user) -> list[RegisteredProduct]:
    """Return RegisteredProduct instances belonging to user (or all for admin)."""
    query = RegisteredProduct.query
    if not user.is_admin:
        query = query.filter_by(customer_id=user.id)
    return query.order_by(RegisteredProduct.product_name.asc()).all()


def get_provider_or_404(provider_id: int, user, require_verified_or_admin: bool = True) -> ServiceProvider:
    """Fetch ServiceProvider or abort 404/403 when unverified and caller is neither owner nor admin."""
    provider = db.session.get(ServiceProvider, provider_id)
    if not provider:
        abort(404)
    if require_verified_or_admin and not provider.is_verified:
        if not (user.is_admin or provider.user_id == user.id):
            abort(403)
    return provider
