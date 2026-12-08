"""Service provider directory and provider claim processing routes."""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from extensions import db
from app.forms.claim_forms import UpdateClaimStatusForm
from app.models.claim import Claim
from app.models.service_provider import ServiceProvider
from app.services.claim_service import (
    provider_respond_to_claim,
    transition_claim_status,
)
from app.utils.constants import ROLE_ADMIN, ROLE_PROVIDER
from app.utils.decorators import role_required
from app.utils.permissions import can_update_claim

provider_bp = Blueprint("providers", __name__, url_prefix="/providers")


@provider_bp.route("/")
@login_required
def provider_list():
    city_filter = request.args.get("city", "").strip()
    q_text = request.args.get("q", "").strip()

    query = ServiceProvider.query
    if not current_user.is_admin:
        query = query.filter_by(is_verified=True)

    if city_filter:
        query = query.filter(ServiceProvider.service_city.ilike(f"%{city_filter}%"))
    if q_text:
        like = f"%{q_text}%"
        query = query.filter(
            db.or_(
                ServiceProvider.company_name.ilike(like),
                ServiceProvider.specialization.ilike(like),
                ServiceProvider.supported_brands.ilike(like),
            )
        )

    providers = query.order_by(
        ServiceProvider.is_verified.desc(), ServiceProvider.rating.desc()
    ).all()
    return render_template(
        "providers/provider_list.html",
        providers=providers,
        city=city_filter,
        q=q_text,
    )


@provider_bp.route("/<int:provider_id>")
@login_required
def provider_details(provider_id: int):
    provider = db.session.get(ServiceProvider, provider_id)
    if not provider:
        abort(404)
    if not provider.is_verified and not (
        current_user.is_admin or provider.user_id == current_user.id
    ):
        abort(403)

    completed_count = provider.assigned_claims.filter_by(status="Resolved").count()
    return render_template(
        "providers/provider_details.html",
        provider=provider,
        completed_count=completed_count,
    )


@provider_bp.route("/claims")
@login_required
@role_required(ROLE_PROVIDER, ROLE_ADMIN)
def provider_claims():
    tab = request.args.get("tab", "all").strip()
    if current_user.is_admin:
        q = Claim.query
    else:
        sp = current_user.service_provider
        if not sp:
            flash("No service provider profile linked to this account.", "warning")
            return redirect(url_for("dashboard.home"))
        q = Claim.query.filter_by(assigned_provider_id=sp.id)

    if tab == "pending":
        q = q.filter(Claim.provider_decision == "Pending")
    elif tab == "active":
        q = q.filter(Claim.status.in_(["Under Review", "Approved", "In Progress"]))
    elif tab == "resolved":
        q = q.filter(Claim.status == "Resolved")

    claims = q.order_by(Claim.updated_at.desc()).all()
    return render_template(
        "providers/provider_claims.html", claims=claims, active_tab=tab
    )


@provider_bp.route("/claims/<int:claim_id>/respond", methods=["POST"])
@login_required
@role_required(ROLE_PROVIDER, ROLE_ADMIN)
def respond_claim(claim_id: int):
    claim = db.session.get(Claim, claim_id)
    if not claim:
        abort(404)
    if not can_update_claim(current_user, claim):
        abort(403)

    decision = request.form.get("decision", "accept")
    reason = request.form.get("reason", "")
    accept = decision == "accept"
    provider_respond_to_claim(claim, accept=accept, actor=current_user, reason=reason)
    if accept:
        flash(f"Accepted claim {claim.claim_number}. Status moved to Under Review.", "success")
    else:
        flash(f"Declined assignment for {claim.claim_number}; returned for reassignment.", "info")
    return redirect(request.referrer or url_for("providers.provider_claims"))


@provider_bp.route("/claims/<int:claim_id>/update", methods=["GET", "POST"])
@login_required
@role_required(ROLE_PROVIDER, ROLE_ADMIN)
def update_claim_status(claim_id: int):
    claim = db.session.get(Claim, claim_id)
    if not claim:
        abort(404)
    if not can_update_claim(current_user, claim):
        abort(403)

    form = UpdateClaimStatusForm()
    if form.validate_on_submit():
        try:
            transition_claim_status(
                claim=claim,
                new_status=form.status.data,
                actor=current_user,
                notes=form.notes.data or "",
                provider_decision=form.provider_decision.data,
                estimated_cost=form.estimated_cost.data,
                covered_amount=form.covered_amount.data,
                rejection_reason=form.rejection_reason.data or "",
                resolution_summary=form.resolution_summary.data or "",
                allow_admin_override=True,
            )
            flash(
                f"Claim {claim.claim_number} updated to '{claim.status}'.",
                "success",
            )
            return redirect(url_for("claims.claim_details", claim_id=claim.id))
        except ValueError as exc:
            flash(str(exc), "danger")

    if not form.is_submitted():
        form.provider_decision.data = claim.provider_decision
        form.status.data = claim.status
        form.estimated_cost.data = claim.estimated_cost
        form.covered_amount.data = claim.covered_amount
        form.rejection_reason.data = claim.rejection_reason
        form.resolution_summary.data = claim.resolution_summary

    return render_template(
        "providers/update_claim_status.html", form=form, claim=claim
    )


@provider_bp.route("/api/list")
@login_required
def api_list_providers():
    """Return JSON list of verified repair partners with active workload."""
    q = ServiceProvider.query
    if not current_user.is_admin:
        q = q.filter_by(is_verified=True)
    rows = q.order_by(ServiceProvider.rating.desc()).all()
    return jsonify([
        {
            "id": sp.id,
            "company_name": sp.company_name,
            "service_city": sp.service_city,
            "specialization": sp.specialization,
            "rating": sp.rating,
            "active_claims": sp.active_claim_count,
            "is_verified": sp.is_verified,
        }
        for sp in rows
    ])
