"""Role-based dashboard routes for customer, service provider, and administrator."""

from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from app.models.activity_log import ActivityLog
from app.models.claim import Claim
from app.models.document import Document
from app.models.registered_product import RegisteredProduct
from app.models.service_provider import ServiceProvider
from app.models.service_record import ServiceRecord
from app.models.user import User
from app.services.report_service import build_analytics_summary
from app.services.warranty_service import get_expiring_warranties
from app.utils.decorators import admin_required, customer_required, provider_required

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


@dashboard_bp.route("/")
@login_required
def home():
    if current_user.is_admin:
        return redirect(url_for("dashboard.admin_dashboard"))
    if current_user.is_provider:
        return redirect(url_for("dashboard.provider_dashboard"))
    return redirect(url_for("dashboard.customer_dashboard"))


@dashboard_bp.route("/customer")
@login_required
@customer_required
def customer_dashboard():
    summary = build_analytics_summary(current_user)
    recent_products = (
        RegisteredProduct.query.filter_by(customer_id=current_user.id)
        .order_by(RegisteredProduct.created_at.desc())
        .limit(5)
        .all()
    )
    expiring_warranties = get_expiring_warranties(current_user, days=45)[:5]
    recent_claims = (
        Claim.query.filter_by(customer_id=current_user.id)
        .order_by(Claim.submitted_at.desc())
        .limit(5)
        .all()
    )
    recent_docs = (
        Document.query.filter_by(uploaded_by_id=current_user.id)
        .order_by(Document.uploaded_at.desc())
        .limit(4)
        .all()
    )
    return render_template(
        "dashboard/customer_dashboard.html",
        summary=summary,
        recent_products=recent_products,
        expiring_warranties=expiring_warranties,
        recent_claims=recent_claims,
        recent_docs=recent_docs,
    )


@dashboard_bp.route("/provider")
@login_required
@provider_required
def provider_dashboard():
    provider = current_user.service_provider
    summary = build_analytics_summary(current_user)
    assigned_claims = []
    pending_acceptance = []
    recent_services = []
    if provider:
        assigned_claims = (
            Claim.query.filter_by(assigned_provider_id=provider.id)
            .order_by(Claim.updated_at.desc())
            .limit(8)
            .all()
        )
        pending_acceptance = [
            c for c in assigned_claims if c.provider_decision == "Pending" and c.is_open
        ]
        recent_services = (
            ServiceRecord.query.filter_by(service_provider_id=provider.id)
            .order_by(ServiceRecord.service_date.desc())
            .limit(5)
            .all()
        )
    return render_template(
        "dashboard/provider_dashboard.html",
        provider=provider,
        summary=summary,
        assigned_claims=assigned_claims,
        pending_acceptance=pending_acceptance,
        recent_services=recent_services,
    )


@dashboard_bp.route("/admin")
@login_required
@admin_required
def admin_dashboard():
    summary = build_analytics_summary(None)
    total_users = User.query.count()
    total_providers = ServiceProvider.query.count()
    verified_providers = ServiceProvider.query.filter_by(is_verified=True).count()
    unverified_providers = ServiceProvider.query.filter_by(is_verified=False).all()
    unassigned_claims = (
        Claim.query.filter(Claim.assigned_provider_id.is_(None))
        .order_by(Claim.submitted_at.desc())
        .limit(6)
        .all()
    )
    recent_claims = Claim.query.order_by(Claim.submitted_at.desc()).limit(6).all()
    recent_logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(8).all()
    all_providers = ServiceProvider.query.filter_by(is_verified=True).order_by(ServiceProvider.company_name.asc()).all()

    return render_template(
        "dashboard/admin_dashboard.html",
        summary=summary,
        total_users=total_users,
        total_providers=total_providers,
        verified_providers=verified_providers,
        unverified_providers=unverified_providers,
        unassigned_claims=unassigned_claims,
        recent_claims=recent_claims,
        recent_logs=recent_logs,
        all_providers=all_providers,
    )
