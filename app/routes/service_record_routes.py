"""Service and repair history log routes."""

from datetime import date
from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from extensions import db
from app.forms.service_provider_forms import ServiceRecordForm
from app.models.claim import Claim
from app.models.registered_product import RegisteredProduct
from app.models.service_record import ServiceRecord
from app.services.service_history_service import add_service_record
from app.utils.constants import ROLE_ADMIN, ROLE_PROVIDER
from app.utils.decorators import role_required

service_record_bp = Blueprint(
    "service_history", __name__, url_prefix="/service-history"
)


@service_record_bp.route("/")
@login_required
def history_list():
    product_id = request.args.get("product_id", type=int)

    q = ServiceRecord.query.join(RegisteredProduct)
    if current_user.is_customer:
        q = q.filter(RegisteredProduct.customer_id == current_user.id)
    elif current_user.is_provider and current_user.service_provider:
        q = q.filter(
            ServiceRecord.service_provider_id == current_user.service_provider.id
        )

    if product_id:
        q = q.filter(ServiceRecord.registered_product_id == product_id)

    records = q.order_by(ServiceRecord.service_date.desc()).all()
    return render_template(
        "service_history/history_list.html",
        records=records,
        selected_product_id=product_id,
    )


@service_record_bp.route("/add", methods=["GET", "POST"])
@login_required
@role_required(ROLE_PROVIDER, ROLE_ADMIN)
def add_record():
    form = ServiceRecordForm()
    if current_user.is_admin:
        products = RegisteredProduct.query.order_by(
            RegisteredProduct.product_name.asc()
        ).all()
        claims = Claim.query.order_by(Claim.submitted_at.desc()).all()
    else:
        sp = current_user.service_provider
        claims = (
            Claim.query.filter_by(assigned_provider_id=sp.id)
            .order_by(Claim.submitted_at.desc())
            .all()
            if sp
            else []
        )
        prod_map = {c.registered_product.id: c.registered_product for c in claims}
        products = list(prod_map.values())

    if not products:
        flash("No assigned products available to log a service report against yet.", "warning")
        return redirect(url_for("providers.provider_claims"))

    form.registered_product_id.choices = [
        (p.id, f"{p.brand} {p.product_name} (S/N: {p.serial_number})") for p in products
    ]
    form.claim_id.choices = [(0, "— Walk-in / Maintenance (No Claim) —")] + [
        (c.id, f"{c.claim_number} — {c.issue_title} ({c.status})") for c in claims
    ]

    if not form.is_submitted():
        form.service_date.data = date.today()
        form.technician_name.data = current_user.full_name
        prefill_claim_id = request.args.get("claim_id", type=int)
        if prefill_claim_id:
            claim_obj = db.session.get(Claim, prefill_claim_id)
            if claim_obj and any(p.id == claim_obj.registered_product_id for p in products):
                form.claim_id.data = claim_obj.id
                form.registered_product_id.data = claim_obj.registered_product_id

    if form.validate_on_submit():
        product = db.session.get(RegisteredProduct, form.registered_product_id.data)
        if not product:
            abort(404)
        claim_obj = (
            db.session.get(Claim, form.claim_id.data)
            if form.claim_id.data and form.claim_id.data > 0
            else None
        )
        mark_resolved = request.form.get("mark_claim_resolved") == "1"

        add_service_record(
            registered_product=product,
            actor=current_user,
            service_date=form.service_date.data,
            service_type=form.service_type.data,
            diagnosis=form.diagnosis.data,
            work_performed=form.work_performed.data,
            parts_replaced=form.parts_replaced.data or "",
            labor_cost=form.labor_cost.data or 0.0,
            parts_cost=form.parts_cost.data or 0.0,
            covered_by_warranty=bool(form.covered_by_warranty.data),
            technician_name=form.technician_name.data or current_user.full_name,
            warranty_on_repair_days=form.warranty_on_repair_days.data or 90,
            next_service_date=form.next_service_date.data,
            completion_notes=form.completion_notes.data or "",
            claim=claim_obj,
            service_provider=current_user.service_provider,
            mark_claim_resolved=mark_resolved,
        )
        flash("Service report recorded and shared with customer.", "success")
        if claim_obj:
            return redirect(url_for("claims.claim_details", claim_id=claim_obj.id))
        return redirect(url_for("service_history.history_list"))

    return render_template("service_history/add_service_record.html", form=form)


@service_record_bp.route("/api/list")
@login_required
def api_list_records():
    """Return JSON list of repair records scoped strictly to caller role."""
    q = ServiceRecord.query.join(RegisteredProduct)
    if current_user.is_customer:
        q = q.filter(RegisteredProduct.customer_id == current_user.id)
    elif current_user.is_provider and current_user.service_provider:
        q = q.filter(ServiceRecord.service_provider_id == current_user.service_provider.id)
    rows = q.order_by(ServiceRecord.service_date.desc()).all()
    return jsonify([
        {
            "id": r.id,
            "product": r.registered_product.product_name,
            "service_type": r.service_type,
            "service_date": r.service_date.isoformat(),
            "total_cost": r.total_cost,
            "covered_by_warranty": r.covered_by_warranty,
        }
        for r in rows
    ])
