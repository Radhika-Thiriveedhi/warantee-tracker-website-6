"""Warranty calculation, extension, and lookup services."""

from datetime import date, timedelta
from flask import url_for
from extensions import db
from app.models.registered_product import RegisteredProduct
from app.models.warranty import Warranty
from app.services.notification_service import create_notification, log_activity
from app.utils.constants import (
    WARRANTY_STATUS_ACTIVE,
    WARRANTY_STATUS_EXPIRED,
    WARRANTY_STATUS_EXPIRING,
)
from app.utils.date_helpers import calculate_expiry_date, format_date_human


def create_warranty(
    registered_product: RegisteredProduct,
    warranty_type: str,
    provider_name: str,
    start_date: date,
    duration_months: int,
    policy_number: str = "",
    coverage_details: str = "",
    deductible_amount: float = 0.0,
    is_extended: bool = False,
    notes: str = "",
    actor_id: int | None = None,
    commit: bool = True,
) -> Warranty:
    """Create a warranty record with automatic expiry calculation."""
    expiry = calculate_expiry_date(start_date, int(duration_months))
    warranty = Warranty(
        registered_product_id=registered_product.id,
        warranty_type=warranty_type,
        provider_name=provider_name or "Manufacturer Standard",
        policy_number=policy_number or "",
        start_date=start_date,
        duration_months=int(duration_months),
        expiry_date=expiry,
        coverage_details=coverage_details
        or "Parts and labor coverage against manufacturing defects.",
        deductible_amount=float(deductible_amount or 0.0),
        is_extended=bool(is_extended),
        notes=notes or "",
    )
    warranty.sync_expiry_and_status()
    db.session.add(warranty)
    db.session.flush()

    if actor_id:
        log_activity(
            actor_id,
            "WARRANTY_ADDED",
            "Warranty",
            warranty.id,
            f"Added {warranty_type} warranty ({duration_months} mo, exp {format_date_human(expiry)}) for {registered_product.product_name}",
        )
    if commit:
        db.session.commit()
    return warranty


def extend_product_warranty(
    registered_product: RegisteredProduct,
    provider_name: str,
    duration_months: int,
    warranty_type: str = "Extended",
    start_date: date | None = None,
    policy_number: str = "",
    coverage_details: str = "",
    deductible_amount: float = 0.0,
    notes: str = "",
    actor_id: int | None = None,
) -> Warranty:
    """Add an extended warranty starting after current expiry (or custom date)."""
    if start_date is None:
        primary = registered_product.primary_warranty
        if primary and primary.expiry_date >= date.today():
            start_date = primary.expiry_date
        else:
            start_date = date.today()

    warranty = create_warranty(
        registered_product=registered_product,
        warranty_type=warranty_type,
        provider_name=provider_name,
        start_date=start_date,
        duration_months=duration_months,
        policy_number=policy_number,
        coverage_details=coverage_details
        or "Extended repair and replacement protection plan.",
        deductible_amount=deductible_amount,
        is_extended=True,
        notes=notes,
        actor_id=actor_id,
        commit=False,
    )

    try:
        link = url_for("warranties.warranty_details", warranty_id=warranty.id)
    except RuntimeError:
        link = ""

    create_notification(
        registered_product.customer_id,
        "Extended Warranty Added",
        f"{registered_product.product_name} is now covered by {provider_name} until {format_date_human(warranty.expiry_date)}.",
        category="system",
        link_url=link,
    )
    db.session.commit()
    return warranty


def get_warranties_for_user(user):
    """Query warranties visible to a user based on role."""
    query = Warranty.query.join(RegisteredProduct)
    if user.is_customer:
        query = query.filter(RegisteredProduct.customer_id == user.id)
    return query.order_by(Warranty.expiry_date.asc()).all()


def get_expiring_warranties(user=None, days: int = 30):
    """Return warranties expiring between today and today + days."""
    today = date.today()
    cutoff = today + timedelta(days=days)
    query = Warranty.query.join(RegisteredProduct).filter(
        Warranty.expiry_date >= today,
        Warranty.expiry_date <= cutoff,
    )
    if user and user.is_customer:
        query = query.filter(RegisteredProduct.customer_id == user.id)
    return query.order_by(Warranty.expiry_date.asc()).all()


def get_expired_warranties(user=None):
    """Return warranties already past expiry date."""
    today = date.today()
    query = Warranty.query.join(RegisteredProduct).filter(Warranty.expiry_date < today)
    if user and user.is_customer:
        query = query.filter(RegisteredProduct.customer_id == user.id)
    return query.order_by(Warranty.expiry_date.desc()).all()


def categorize_warranties(warranties: list[Warranty], threshold_days: int = 30) -> dict:
    """Group warranties into active, expiring_soon, and expired buckets."""
    buckets = {
        WARRANTY_STATUS_ACTIVE: [],
        WARRANTY_STATUS_EXPIRING: [],
        WARRANTY_STATUS_EXPIRED: [],
    }
    for w in warranties:
        st = w.computed_status(threshold_days=threshold_days)
        buckets.setdefault(st, []).append(w)
    return buckets
