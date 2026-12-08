"""Warranty claim submission, tracking, edit, assignment, and history routes."""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from extensions import db
from app.forms.claim_forms import (
    AssignClaimProviderForm,
    EditClaimForm,
    SubmitClaimForm,
)
from app.models.claim import Claim
from app.models.registered_product import RegisteredProduct
from app.models.service_provider import ServiceProvider
from app.services.claim_service import (
    assign_provider_to_claim,
    submit_claim as create_claim_record,
    transition_claim_status,
)
from app.services.document_service import store_document
from app.services.notification_service import log_activity
from app.utils.constants import (
    CLAIM_STATUS_CANCELLED,
    CLAIM_STATUS_SUBMITTED,
    CLAIM_STATUS_UNDER_REVIEW,
    CLAIM_STATUSES,
    ROLE_ADMIN,
    ROLE_CUSTOMER,
)
from app.utils.decorators import admin_required, role_required
from app.utils.permissions import get_accessible_products_for_user, get_claim_or_404

claim_bp = Blueprint("claims", __name__, url_prefix="/claims")


@claim_bp.route("/")
@login_required
def claim_list():
    status_filter = request.args.get("status", "").strip()
    query_text = request.args.get("q", "").strip()

    q = Claim.query.join(RegisteredProduct)
    if current_user.is_customer:
        q = q.filter(Claim.customer_id == current_user.id)
    elif current_user.is_provider and current_user.service_provider:
        q = q.filter(Claim.assigned_provider_id == current_user.service_provider.id)

    if status_filter:
        q = q.filter(Claim.status == status_filter)
    if query_text:
        like = f"%{query_text}%"
        q = q.filter(
            db.or_(
                Claim.claim_number.ilike(like),
                Claim.issue_title.ilike(like),
                RegisteredProduct.product_name.ilike(like),
                RegisteredProduct.serial_number.ilike(like),
            )
        )

    claims = q.order_by(Claim.submitted_at.desc()).all()
    return render_template(
        "claims/claim_list.html",
        claims=claims,
        statuses=CLAIM_STATUSES,
        selected_status=status_filter,
        q=query_text,
    )


@claim_bp.route("/submit", methods=["GET", "POST"])
@login_required
@role_required(ROLE_CUSTOMER, ROLE_ADMIN)
def submit_claim():
    form = SubmitClaimForm()
    products = get_accessible_products_for_user(current_user)

    if not products:
        flash("Please register a product first before submitting a claim.", "warning")
        return redirect(url_for("products.register_product"))

    providers = (
        ServiceProvider.query.filter_by(is_verified=True, is_available=True)
        .order_by(ServiceProvider.rating.desc())
        .all()
    )

    form.registered_product_id.choices = [
        (
            p.id,
            f"{p.brand} {p.product_name} (S/N: {p.serial_number}) — {p.warranty_status}",
        )
        for p in products
    ]
    form.preferred_provider_id.choices = [
        (0, "Auto-match best certified service center")
    ] + [
        (sp.id, f"{sp.company_name} — {sp.specialization} ({sp.service_city or 'Nationwide'})")
        for sp in providers
    ]

    if not form.is_submitted():
        prefill_pid = request.args.get("product_id", type=int)
        if prefill_pid and any(p.id == prefill_pid for p in products):
            form.registered_product_id.data = prefill_pid

    product_warranty_meta = {
        p.id: {
            "status": p.warranty_status,
            "expiry": (
                p.primary_warranty.expiry_date.strftime("%d %b %Y")
                if p.primary_warranty
                else "None"
            ),
            "days": p.days_remaining,
            "provider": (
                p.primary_warranty.provider_name if p.primary_warranty else "None"
            ),
        }
        for p in products
    }

    if form.validate_on_submit():
        product = db.session.get(RegisteredProduct, form.registered_product_id.data)
        if not product:
            abort(404)
        if not current_user.is_admin and product.customer_id != current_user.id:
            abort(403)

        try:
            claim = create_claim_record(
                customer=product.customer,
                registered_product=product,
                claim_type=form.claim_type.data,
                issue_category=form.issue_category.data,
                issue_title=form.issue_title.data,
                issue_description=form.issue_description.data,
                priority=form.priority.data,
                preferred_provider_id=form.preferred_provider_id.data,
                attachment_file=form.attachment.data,
            )
            flash(
                f"Claim {claim.claim_number} submitted successfully!",
                "success",
            )
            return redirect(url_for("claims.claim_details", claim_id=claim.id))
        except ValueError as exc:
            flash(str(exc), "danger")

    return render_template(
        "claims/submit_claim.html",
        form=form,
        product_warranty_meta=product_warranty_meta,
    )


@claim_bp.route("/<int:claim_id>")
@login_required
def claim_details(claim_id: int):
    claim = get_claim_or_404(claim_id, current_user)

    assign_form = AssignClaimProviderForm()
    providers = (
        ServiceProvider.query.filter_by(is_verified=True)
        .order_by(ServiceProvider.company_name.asc())
        .all()
    )
    assign_form.assigned_provider_id.choices = [
        (sp.id, f"{sp.company_name} ({sp.specialization})") for sp in providers
    ]
    if claim.assigned_provider_id:
        assign_form.assigned_provider_id.data = claim.assigned_provider_id

    return render_template(
        "claims/claim_details.html",
        claim=claim,
        assign_form=assign_form,
        has_providers=bool(providers),
    )


@claim_bp.route("/<int:claim_id>/edit", methods=["GET", "POST"])
@login_required
def edit_claim(claim_id: int):
    claim = db.session.get(Claim, claim_id)
    if not claim:
        abort(404)
    if not (current_user.is_admin or claim.customer_id == current_user.id):
        abort(403)
    if claim.status != CLAIM_STATUS_SUBMITTED and not current_user.is_admin:
        flash(
            "Claims can only be edited by customers while in 'Submitted' status.",
            "warning",
        )
        return redirect(url_for("claims.claim_details", claim_id=claim.id))

    form = EditClaimForm()
    if form.validate_on_submit():
        claim.claim_type = form.claim_type.data
        claim.issue_category = form.issue_category.data
        claim.issue_title = form.issue_title.data.strip()
        claim.issue_description = form.issue_description.data.strip()
        claim.priority = form.priority.data

        if form.attachment.data and getattr(form.attachment.data, "filename", ""):
            store_document(
                registered_product=claim.registered_product,
                uploaded_by=current_user,
                file_storage=form.attachment.data,
                document_type="Claim Photo",
                title=f"{claim.claim_number} — Additional Attachment",
                claim=claim,
                commit=False,
            )

        log_activity(
            current_user.id,
            "CLAIM_EDITED",
            "Claim",
            claim.id,
            f"Updated details for {claim.claim_number}",
        )
        db.session.commit()
        flash("Claim updated.", "success")
        return redirect(url_for("claims.claim_details", claim_id=claim.id))

    if not form.is_submitted():
        form.claim_type.data = claim.claim_type
        form.issue_category.data = claim.issue_category
        form.issue_title.data = claim.issue_title
        form.issue_description.data = claim.issue_description
        form.priority.data = claim.priority

    return render_template("claims/edit_claim.html", form=form, claim=claim)


@claim_bp.route("/<int:claim_id>/cancel", methods=["POST"])
@login_required
def cancel_claim(claim_id: int):
    claim = db.session.get(Claim, claim_id)
    if not claim:
        abort(404)
    if not (current_user.is_admin or claim.customer_id == current_user.id):
        abort(403)
    if claim.status not in (CLAIM_STATUS_SUBMITTED, CLAIM_STATUS_UNDER_REVIEW) and not current_user.is_admin:
        flash("Only submitted or under-review claims can be cancelled.", "warning")
        return redirect(url_for("claims.claim_details", claim_id=claim.id))

    transition_claim_status(
        claim=claim,
        new_status=CLAIM_STATUS_CANCELLED,
        actor=current_user,
        notes="Claim cancelled by customer.",
    )
    flash(f"Claim {claim.claim_number} has been cancelled.", "info")
    return redirect(url_for("claims.claim_details", claim_id=claim.id))


@claim_bp.route("/<int:claim_id>/history")
@login_required
def claim_history(claim_id: int):
    claim = get_claim_or_404(claim_id, current_user)
    return render_template("claims/claim_history.html", claim=claim)


@claim_bp.route("/<int:claim_id>/assign", methods=["POST"])
@login_required
@admin_required
def assign_provider(claim_id: int):
    claim = db.session.get(Claim, claim_id)
    if not claim:
        abort(404)
    form = AssignClaimProviderForm()
    providers = ServiceProvider.query.filter_by(is_verified=True).all()
    form.assigned_provider_id.choices = [(sp.id, sp.company_name) for sp in providers]

    if form.validate_on_submit():
        try:
            assign_provider_to_claim(
                claim,
                form.assigned_provider_id.data,
                current_user,
                notes=form.notes.data or "",
            )
            flash("Service provider assigned.", "success")
        except ValueError as exc:
            flash(str(exc), "danger")
    return redirect(url_for("claims.claim_details", claim_id=claim.id))


from app.utils.sla import compute_claim_sla_status


@claim_bp.route("/api/list")
@login_required
def api_list_claims():
    """Return JSON list of claims scoped by customer, assigned provider, or admin."""
    q = Claim.query
    if current_user.is_customer:
        q = q.filter(Claim.customer_id == current_user.id)
    elif current_user.is_provider and current_user.service_provider:
        q = q.filter(Claim.assigned_provider_id == current_user.service_provider.id)
    claims = q.order_by(Claim.submitted_at.desc()).all()
    return jsonify([
        {
            "id": c.id,
            "claim_number": c.claim_number,
            "status": c.status,
            "priority": c.priority,
            "provider_decision": c.provider_decision,
            "sla": compute_claim_sla_status(c),
        }
        for c in claims
    ])
