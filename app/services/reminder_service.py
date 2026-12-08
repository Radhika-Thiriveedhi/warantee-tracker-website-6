"""Automated warranty expiry reminder scanner and alert generator."""

from datetime import date
from flask import url_for
from extensions import db
from app.models.warranty import Warranty
from app.services.notification_service import create_notification, log_activity
from app.utils.date_helpers import format_date_human


def scan_and_send_expiry_reminders(
    as_of: date | None = None, user_id: int | None = None
) -> dict:
    """Scan warranties and dispatch 30-day (customizable) and 7-day reminders.

    Returns summary counts: {"reminders_30": int, "reminders_7": int, "total": int}.
    """
    ref_date = as_of or date.today()
    query = Warranty.query
    if user_id is not None:
        from app.models.registered_product import RegisteredProduct

        query = query.join(RegisteredProduct).filter(
            RegisteredProduct.customer_id == user_id
        )

    warranties = query.all()
    count_30 = 0
    count_7 = 0

    for warranty in warranties:
        product = warranty.registered_product
        customer = product.customer
        lead_days = 30
        if customer and customer.customer_profile:
            lead_days = customer.customer_profile.reminder_days_before or 30

        days_left = warranty.days_remaining(as_of=ref_date)
        warranty.status = warranty.computed_status(
            as_of=ref_date, threshold_days=lead_days
        )

        if days_left < 0:
            continue

        try:
            link = url_for("warranties.warranty_details", warranty_id=warranty.id)
        except RuntimeError:
            link = ""

        if 7 < days_left <= lead_days and not warranty.reminder_sent_30:
            create_notification(
                customer.id,
                f"Warranty Expiring in {days_left} Days",
                f"Coverage for {product.brand} {product.product_name} (S/N {product.serial_number}) ends on {format_date_human(warranty.expiry_date)}.",
                category="warranty_expiring",
                link_url=link,
            )
            warranty.reminder_sent_30 = True
            count_30 += 1

        elif 0 <= days_left <= 7 and not warranty.reminder_sent_7:
            create_notification(
                customer.id,
                f"Urgent: Warranty Ends in {days_left} Day{'s' if days_left != 1 else ''}",
                f"Final week of warranty coverage for {product.brand} {product.product_name} ({format_date_human(warranty.expiry_date)}). Consider submitting any pending issues or adding extended protection.",
                category="warranty_expiring",
                link_url=link,
            )
            warranty.reminder_sent_7 = True
            warranty.reminder_sent_30 = True
            count_7 += 1

    total = count_30 + count_7
    if total > 0:
        log_activity(
            user_id,
            "REMINDERS_DISPATCHED",
            "Warranty",
            None,
            f"Generated {total} warranty expiry reminder(s) ({count_30} upcoming, {count_7} urgent).",
        )
    db.session.commit()
    return {"reminders_30": count_30, "reminders_7": count_7, "total": total}
