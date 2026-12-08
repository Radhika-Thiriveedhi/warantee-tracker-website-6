"""Claim submission, provider routing, and lifecycle state machine service."""

from datetime import datetime, timezone
from flask import url_for
from extensions import db
from app.models.claim import Claim
from app.models.claim_status_history import ClaimStatusHistory
from app.models.service_provider import ServiceProvider
from app.services.document_service import store_document
from app.services.notification_service import create_notification, log_activity
from app.utils.constants import (
    ALLOWED_CLAIM_TRANSITIONS,
    CLAIM_STATUS_RESOLVED,
    CLAIM_STATUS_SUBMITTED,
    CLAIM_STATUS_UNDER_REVIEW,
)


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _claim_detail_link(claim_id: int) -> str:
    """Safely resolve claim detail URL even when invoked outside an HTTP request context."""
    try:
        return url_for("claims.claim_details", claim_id=claim_id)
    except RuntimeError:
        return ""


def _append_claim_history(claim_id: int, old_status: str, new_status: str, changed_by_id: int, notes: str) -> None:
    """Record an immutable ClaimStatusHistory entry within the active session."""
    db.session.add(
        ClaimStatusHistory(
            claim_id=claim_id,
            old_status=old_status,
            new_status=new_status,
            changed_by_id=changed_by_id,
            notes=notes,
        )
    )


def generate_claim_number() -> str:
    """Generate unique readable ticket number like CLM-2026-0007."""
    year = _utc_now().year
    last_claim = Claim.query.order_by(Claim.id.desc()).first()
    next_seq = (last_claim.id + 1) if last_claim else 1
    candidate = f"CLM-{year}-{next_seq:04d}"
    while Claim.query.filter_by(claim_number=candidate).first() is not None:
        next_seq += 1
        candidate = f"CLM-{year}-{next_seq:04d}"
    return candidate


def auto_select_provider(registered_product) -> ServiceProvider | None:
    """Pick a verified, available service provider matching brand/category and lowest workload."""
    providers = ServiceProvider.query.filter_by(
        is_verified=True, is_available=True
    ).all()
    if not providers:
        return None

    brand = (registered_product.brand or "").lower()
    cat_name = (
        registered_product.category.name.lower()
        if registered_product.category
        else ""
    )

    def score_provider(sp: ServiceProvider) -> tuple:
        brands_text = (sp.supported_brands or "").lower()
        spec_text = (sp.specialization or "").lower()
        brand_match = 1 if brand and brand in brands_text else 0
        cat_match = 1 if cat_name and any(w in spec_text for w in cat_name.split()) else 0
        active = sp.active_claim_count
        return (-brand_match, -cat_match, active, -sp.rating)

    providers.sort(key=score_provider)
    return providers[0]


def submit_claim(
    customer,
    registered_product,
    claim_type: str,
    issue_category: str,
    issue_title: str,
    issue_description: str,
    priority: str = "Medium",
    preferred_provider_id: int | None = None,
    attachment_file=None,
) -> Claim:
    """Create a warranty claim, assign provider, log history, and dispatch alerts."""
    active_warranty = registered_product.primary_warranty
    provider = None
    if preferred_provider_id and preferred_provider_id > 0:
        provider = db.session.get(ServiceProvider, preferred_provider_id)
    if provider is None:
        provider = auto_select_provider(registered_product)

    claim = Claim(
        claim_number=generate_claim_number(),
        registered_product_id=registered_product.id,
        warranty_id=active_warranty.id if active_warranty else None,
        customer_id=customer.id,
        assigned_provider_id=provider.id if provider else None,
        claim_type=claim_type,
        issue_category=issue_category,
        issue_title=issue_title.strip(),
        issue_description=issue_description.strip(),
        priority=priority,
        status=CLAIM_STATUS_SUBMITTED,
        provider_decision="Pending",
    )
    db.session.add(claim)
    db.session.flush()

    history_note = (
        f"Claim submitted for {registered_product.brand} {registered_product.product_name}."
    )
    if provider:
        history_note += f" Routed to {provider.company_name}."
    db.session.add(
        ClaimStatusHistory(
            claim_id=claim.id,
            old_status="",
            new_status=CLAIM_STATUS_SUBMITTED,
            changed_by_id=customer.id,
            notes=history_note,
        )
    )

    if attachment_file and getattr(attachment_file, "filename", ""):
        store_document(
            registered_product=registered_product,
            uploaded_by=customer,
            file_storage=attachment_file,
            document_type="Claim Photo",
            title=f"{claim.claim_number} — Attachment",
            claim=claim,
            notes=issue_title,
            commit=False,
        )

    try:
        claim_link = url_for("claims.claim_details", claim_id=claim.id)
    except RuntimeError:
        claim_link = ""

    create_notification(
        customer.id,
        f"Claim {claim.claim_number} Submitted",
        f"We've logged your {claim_type.lower()} request for {registered_product.product_name}.",
        category="claim_update",
        link_url=claim_link,
    )

    if provider and provider.user_id:
        create_notification(
            provider.user_id,
            f"New Assigned Claim: {claim.claim_number}",
            f"{customer.full_name} submitted a {priority.lower()}-priority {claim_type.lower()} claim for {registered_product.brand} {registered_product.product_name}.",
            category="claim_assigned",
            link_url=claim_link,
        )

    log_activity(
        customer.id,
        "CLAIM_SUBMITTED",
        "Claim",
        claim.id,
        f"Submitted {claim.claim_number} ({claim_type}) for {registered_product.product_name}",
    )
    db.session.commit()
    return claim


def transition_claim_status(
    claim: Claim,
    new_status: str,
    actor,
    notes: str = "",
    provider_decision: str | None = None,
    estimated_cost: float | None = None,
    covered_amount: float | None = None,
    rejection_reason: str = "",
    resolution_summary: str = "",
    allow_admin_override: bool = True,
    force_transition: bool = False,
) -> Claim:
    """Validate and perform a claim status change with full audit trail."""
    old_status = claim.status
    if new_status != old_status:
        allowed = ALLOWED_CLAIM_TRANSITIONS.get(old_status, set())
        if (
            new_status not in allowed
            and not force_transition
            and not (allow_admin_override and actor.is_admin)
        ):
            raise ValueError(
                f"Cannot transition claim from '{old_status}' directly to '{new_status}'."
            )

    claim.status = new_status
    if provider_decision:
        claim.provider_decision = provider_decision
    if estimated_cost is not None:
        claim.estimated_cost = float(estimated_cost or 0.0)
    if covered_amount is not None:
        claim.covered_amount = float(covered_amount or 0.0)
    if rejection_reason:
        claim.rejection_reason = rejection_reason.strip()
    if resolution_summary:
        claim.resolution_summary = resolution_summary.strip()
    if new_status == CLAIM_STATUS_RESOLVED and not claim.resolved_at:
        claim.resolved_at = _utc_now()

    if new_status != old_status or notes or resolution_summary:
        db.session.add(
            ClaimStatusHistory(
                claim_id=claim.id,
                old_status=old_status,
                new_status=new_status,
                changed_by_id=actor.id,
                notes=(notes or resolution_summary or rejection_reason or f"Updated to {new_status}").strip(),
            )
        )

    try:
        link = url_for("claims.claim_details", claim_id=claim.id)
    except RuntimeError:
        link = ""

    create_notification(
        claim.customer_id,
        f"Claim {claim.claim_number}: {new_status}",
        f"Status updated from {old_status} to {new_status}. {notes or resolution_summary}".strip(),
        category="claim_update",
        link_url=link,
    )

    log_activity(
        actor.id,
        "CLAIM_STATUS_UPDATED",
        "Claim",
        claim.id,
        f"{claim.claim_number}: {old_status} -> {new_status}",
    )
    db.session.commit()
    return claim


def assign_provider_to_claim(
    claim: Claim, provider_id: int, actor, notes: str = ""
) -> Claim:
    """Assign or reassign a claim to a service provider."""
    provider = db.session.get(ServiceProvider, provider_id)
    if not provider:
        raise ValueError("Selected service provider was not found.")

    claim.assigned_provider_id = provider.id
    claim.provider_decision = "Pending"
    if claim.status == CLAIM_STATUS_SUBMITTED:
        claim.status = CLAIM_STATUS_UNDER_REVIEW

    db.session.add(
        ClaimStatusHistory(
            claim_id=claim.id,
            old_status=claim.status,
            new_status=claim.status,
            changed_by_id=actor.id,
            notes=notes or f"Assigned to {provider.company_name}.",
        )
    )

    try:
        link = url_for("claims.claim_details", claim_id=claim.id)
    except RuntimeError:
        link = ""

    if provider.user_id:
        create_notification(
            provider.user_id,
            f"Claim {claim.claim_number} Assigned",
            f"Admin assigned {claim.claim_number} ({claim.registered_product.product_name}) to your workshop.",
            category="claim_assigned",
            link_url=link,
        )
    create_notification(
        claim.customer_id,
        f"Service Center Assigned ({claim.claim_number})",
        f"{provider.company_name} has been assigned to review your claim.",
        category="claim_update",
        link_url=link,
    )
    log_activity(
        actor.id,
        "CLAIM_PROVIDER_ASSIGNED",
        "Claim",
        claim.id,
        f"Assigned {claim.claim_number} to {provider.company_name}",
    )
    db.session.commit()
    return claim


def provider_respond_to_claim(
    claim: Claim, accept: bool, actor, reason: str = ""
) -> Claim:
    """Allow an assigned service provider to accept or decline a claim assignment."""
    if accept:
        claim.provider_decision = "Accepted"
        next_status = (
            CLAIM_STATUS_UNDER_REVIEW
            if claim.status == CLAIM_STATUS_SUBMITTED
            else claim.status
        )
        return transition_claim_status(
            claim,
            next_status,
            actor,
            notes=reason or "Service center accepted the assignment and began inspection.",
            provider_decision="Accepted",
        )

    old_provider = (
        claim.assigned_provider.company_name if claim.assigned_provider else "Provider"
    )
    claim.provider_decision = "Rejected"
    claim.assigned_provider_id = None
    claim.rejection_reason = (reason or "Workload or parts unavailable").strip()

    db.session.add(
        ClaimStatusHistory(
            claim_id=claim.id,
            old_status=claim.status,
            new_status=claim.status,
            changed_by_id=actor.id,
            notes=f"{old_provider} declined assignment: {claim.rejection_reason}. Awaiting reassignment.",
        )
    )
    create_notification(
        claim.customer_id,
        f"Reassigning Claim {claim.claim_number}",
        f"{old_provider} could not take this repair right now. Our team is assigning another certified center.",
        category="claim_update",
    )
    log_activity(
        actor.id,
        "CLAIM_ASSIGNMENT_DECLINED",
        "Claim",
        claim.id,
        f"{old_provider} declined assignment for {claim.claim_number}",
    )
    db.session.commit()
    return claim
