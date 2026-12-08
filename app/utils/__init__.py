"""Shared utility exports for ClaimMate."""

from app.utils.date_helpers import format_currency, format_date_human, format_days_label
from app.utils.permissions import (
    can_access_document,
    can_edit_product,
    can_update_claim,
    can_view_claim,
    can_view_product,
    get_accessible_products_for_user,
    get_claim_or_404,
    get_document_or_404,
    get_product_or_404,
)

__all__ = [
    "format_currency", "format_date_human", "format_days_label",
    "can_access_document", "can_edit_product", "can_update_claim", "can_view_claim",
    "can_view_product", "get_accessible_products_for_user", "get_claim_or_404",
    "get_document_or_404", "get_product_or_404",
]
