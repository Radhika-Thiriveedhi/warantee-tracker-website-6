"""Service & repair record logging business service."""

from datetime import date
from flask import url_for
from extensions import db
from app.models.service_record import ServiceRecord
from app.services.claim_service import transition_claim_status
from app.services.notification_service import create_notification, log_activity
from app.utils.constants import CLAIM_STATUS_RESOLVED


def add_service_record(
    registered_product,
    actor,
    service_date: date,
    service_type: str,
    diagnosis: str,
    work_performed: str,
    parts_replaced: str = "",
    labor_cost: float = 0.0,
    parts_cost: float = 0.0,
    covered_by_warranty: bool = True,
    technician_name: str = "",
    warranty_on_repair_days: int = 90,
    next_service_date: date | None = None,
    completion_notes: str = "",
    claim=None,
    service_provider=None,
    mark_claim_resolved: bool = False,
) -> ServiceRecord:
    """Create a repair/maintenance log and optionally resolve linked claim."""
    record = ServiceRecord(
        claim_id=claim.id if claim else None,
        registered_product_id=registered_product.id,
        service_provider_id=(
            service_provider.id
            if service_provider
            else (claim.assigned_provider_id if claim else None)
        ),
        performed_by_id=actor.id,
        service_date=service_date,
        service_type=service_type,
        diagnosis=diagnosis.strip(),
        work_performed=work_performed.strip(),
        parts_replaced=(parts_replaced or "").strip(),
        labor_cost=float(labor_cost or 0.0),
        parts_cost=float(parts_cost or 0.0),
        covered_by_warranty=bool(covered_by_warranty),
        technician_name=(technician_name or actor.full_name or "").strip(),
        warranty_on_repair_days=int(warranty_on_repair_days or 0),
        next_service_date=next_service_date,
        completion_notes=(completion_notes or "").strip(),
    )
    record.compute_total()
    db.session.add(record)
    db.session.flush()

    try:
        link = url_for(
            "products.product_details", product_id=registered_product.id
        )
    except RuntimeError:
        link = ""

    create_notification(
        registered_product.customer_id,
        f"Service Report Added: {registered_product.product_name}",
        f"{service_type} logged on {service_date.strftime('%d %b %Y')}: {work_performed[:120]}",
        category="service_completed",
        link_url=link,
    )

    log_activity(
        actor.id,
        "SERVICE_RECORD_ADDED",
        "ServiceRecord",
        record.id,
        f"Logged {service_type} for {registered_product.brand} {registered_product.product_name}",
    )

    if claim and mark_claim_resolved and claim.status != CLAIM_STATUS_RESOLVED:
        covered_val = record.total_cost if covered_by_warranty else 0.0
        transition_claim_status(
            claim=claim,
            new_status=CLAIM_STATUS_RESOLVED,
            actor=actor,
            notes=completion_notes or work_performed,
            provider_decision="Accepted",
            covered_amount=covered_val,
            resolution_summary=f"{service_type}: {work_performed}",
            allow_admin_override=True,
            force_transition=True,
        )
    else:
        db.session.commit()

    return record
