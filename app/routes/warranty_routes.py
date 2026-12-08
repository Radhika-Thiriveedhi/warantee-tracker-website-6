"""Warranty tracking, expiry views, extensions, and live date calculator routes."""

from datetime import date, datetime
from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from extensions import db
from app.forms.warranty_forms import WarrantyForm
from app.models.registered_product import RegisteredProduct
from app.models.warranty import Warranty
from app.services.reminder_service import scan_and_send_expiry_reminders
from app.services.warranty_service import (
    categorize_warranties,
    create_warranty,
    extend_product_warranty,
    get_expired_warranties,
    get_expiring_warranties,
    get_warranties_for_user,
)
from app.utils.date_helpers import calculate_expiry_date, format_date_human
from app.utils.sla import calculate_warranty_health_score
from app.utils.permissions import can_edit_product, can_view_product, get_accessible_products_for_user, get_product_or_404

warranty_bp = Blueprint("warranties", __name__, url_prefix="/warranties")


@warranty_bp.route("/")
@login_required
def warranty_list():
    warranties = get_warranties_for_user(current_user)
    buckets = categorize_warranties(warranties)
    return render_template(
        "warranties/warranty_list.html",
        warranties=warranties,
        buckets=buckets,
    )


@warranty_bp.route("/expiring-soon")
@login_required
def expiring_soon():
    days = request.args.get("days", 30, type=int)
    days = max(7, min(days, 365))
    warranties = get_expiring_warranties(current_user, days=days)
    return render_template(
        "warranties/expiring_soon.html", warranties=warranties, days=days
    )


@warranty_bp.route("/expired")
@login_required
def expired_warranties():
    warranties = get_expired_warranties(current_user)
    return render_template("warranties/expired_warranties.html", warranties=warranties)


@warranty_bp.route("/<int:warranty_id>")
@login_required
def warranty_details(warranty_id: int):
    warranty = db.session.get(Warranty, warranty_id)
    if not warranty:
        abort(404)
    if not can_view_product(current_user, warranty.registered_product):
        abort(403)
    return render_template("warranties/warranty_details.html", warranty=warranty)


@warranty_bp.route("/add", methods=["GET", "POST"])
@warranty_bp.route("/extend/<int:product_id>", methods=["GET", "POST"])
@login_required
def add_or_extend(product_id: int | None = None):
    if product_id is not None:
        get_product_or_404(product_id, current_user, require_edit=True)
    form = WarrantyForm()
    products = get_accessible_products_for_user(current_user)
    if not products:
        flash("Register a product first before adding a warranty.", "warning")
        return redirect(url_for("products.register_product"))

    form.registered_product_id.choices = [
        (p.id, f"{p.brand} {p.product_name} ({p.serial_number})") for p in products
    ]

    if not form.is_submitted():
        selected_product = (
            db.session.get(RegisteredProduct, product_id)
            if product_id
            else products[0]
        )
        if selected_product:
            if not can_edit_product(current_user, selected_product):
                abort(403)
            form.registered_product_id.data = selected_product.id
            primary = selected_product.primary_warranty
            if primary and primary.expiry_date >= date.today():
                form.start_date.data = primary.expiry_date
            else:
                form.start_date.data = date.today()
            form.provider_name.data = f"{selected_product.brand} Care+"

    if form.validate_on_submit():
        target = db.session.get(RegisteredProduct, form.registered_product_id.data)
        if not target or not can_edit_product(current_user, target):
            abort(403)

        if form.is_extended.data:
            w = extend_product_warranty(
                registered_product=target,
                provider_name=form.provider_name.data,
                duration_months=form.duration_months.data,
                warranty_type=form.warranty_type.data,
                start_date=form.start_date.data,
                policy_number=form.policy_number.data or "",
                coverage_details=form.coverage_details.data or "",
                deductible_amount=form.deductible_amount.data or 0.0,
                notes=form.notes.data or "",
                actor_id=current_user.id,
            )
            flash(
                f"Extended warranty active until {format_date_human(w.expiry_date)}.",
                "success",
            )
        else:
            w = create_warranty(
                registered_product=target,
                warranty_type=form.warranty_type.data,
                provider_name=form.provider_name.data,
                start_date=form.start_date.data,
                duration_months=form.duration_months.data,
                policy_number=form.policy_number.data or "",
                coverage_details=form.coverage_details.data or "",
                deductible_amount=form.deductible_amount.data or 0.0,
                is_extended=False,
                notes=form.notes.data or "",
                actor_id=current_user.id,
            )
            flash(
                f"Warranty added (expires {format_date_human(w.expiry_date)}).",
                "success",
            )
        return redirect(url_for("warranties.warranty_details", warranty_id=w.id))

    return render_template("warranties/warranty_details.html", form=form, warranty=None)


@warranty_bp.route("/run-reminders", methods=["POST"])
@login_required
def run_reminders():
    uid = None if current_user.is_admin else current_user.id
    res = scan_and_send_expiry_reminders(user_id=uid)
    if res["total"] > 0:
        flash(
            f"Generated {res['total']} new warranty expiry notification(s).",
            "success",
        )
    else:
        flash("All upcoming warranty reminders are already up to date.", "info")
    return redirect(request.referrer or url_for("warranties.expiring_soon"))


@warranty_bp.route("/api/calculate")
def api_calculate_expiry():
    start_str = request.args.get("start_date", "")
    months = request.args.get("months", 12, type=int)
    try:
        start = datetime.strptime(start_str, "%Y-%m-%d").date()
        expiry = calculate_expiry_date(start, max(1, min(months, 240)))
        days_left = (expiry - date.today()).days
        return jsonify(
            {
                "expiry_iso": expiry.isoformat(),
                "expiry_human": format_date_human(expiry),
                "days_remaining": days_left,
            }
        )
    except Exception:
        return jsonify({"error": "Invalid date or duration"}), 400


@warranty_bp.route("/api/list")
@login_required
def api_list_warranties():
    """Return JSON summary of accessible warranties sorted by upcoming expiry."""
    warranties = get_warranties_for_user(current_user)
    return jsonify([
        {
            "id": w.id,
            "warranty_type": w.warranty_type,
            "provider_name": w.provider_name,
            "expiry_date": w.expiry_date.isoformat(),
            "days_remaining": w.days_remaining(),
            "status": w.computed_status(),
        }
        for w in warranties
    ])


@warranty_bp.route("/api/health-score")
@login_required
def api_health_score():
    """Compute portfolio warranty readiness score for the signed-in user."""
    buckets = categorize_warranties(get_warranties_for_user(current_user))
    active = len(buckets.get("Active", []))
    expiring = len(buckets.get("Expiring Soon", []))
    expired = len(buckets.get("Expired", []))
    return jsonify({
        "active": active,
        "expiring_soon": expiring,
        "expired": expired,
        "health_score": calculate_warranty_health_score(active, expiring, expired),
    })
