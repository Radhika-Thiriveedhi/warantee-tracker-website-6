"""Object-level permission checks across roles."""

from app.utils.constants import ROLE_ADMIN, ROLE_CUSTOMER, ROLE_PROVIDER


def can_view_product(user, registered_product) -> bool:
    """Customer owns product, Admin views all, Provider views if assigned a claim."""
    if not user or not user.is_authenticated:
        return False
    if user.role == ROLE_ADMIN:
        return True
    if user.role == ROLE_CUSTOMER:
        return registered_product.customer_id == user.id
    if user.role == ROLE_PROVIDER and user.service_provider:
        pid = user.service_provider.id
        return any(c.assigned_provider_id == pid for c in registered_product.claims)
    return False


def can_edit_product(user, registered_product) -> bool:
    """Owner customer or admin can edit/delete a registered product."""
    if not user or not user.is_authenticated:
        return False
    if user.role == ROLE_ADMIN:
        return True
    return user.role == ROLE_CUSTOMER and registered_product.customer_id == user.id


def can_view_claim(user, claim) -> bool:
    """Customer owner, assigned provider, or admin can view claim."""
    if not user or not user.is_authenticated:
        return False
    if user.role == ROLE_ADMIN:
        return True
    if user.role == ROLE_CUSTOMER:
        return claim.customer_id == user.id
    if user.role == ROLE_PROVIDER and user.service_provider:
        return claim.assigned_provider_id == user.service_provider.id
    return False


def can_update_claim(user, claim) -> bool:
    """Assigned provider or admin can process/update claim status."""
    if not user or not user.is_authenticated:
        return False
    if user.role == ROLE_ADMIN:
        return True
    if user.role == ROLE_PROVIDER and user.service_provider:
        return claim.assigned_provider_id == user.service_provider.id
    return False


def can_access_document(user, document) -> bool:
    """Check whether user is authorized to view or download a stored document."""
    if not user or not user.is_authenticated:
        return False
    if user.role == ROLE_ADMIN:
        return True
    if document.uploaded_by_id == user.id:
        return True
    if document.registered_product and can_view_product(user, document.registered_product):
        return True
    if document.claim and can_view_claim(user, document.claim):
        return True
    return False
