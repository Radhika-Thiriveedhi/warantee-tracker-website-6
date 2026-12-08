"""Administrator management console routes for users, products, providers, claims, and logs."""

import re
from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from extensions import db
from app.models.activity_log import ActivityLog
from app.models.claim import Claim
from app.models.product import Product
from app.models.product_category import ProductCategory
from app.models.registered_product import RegisteredProduct
from app.models.service_provider import ServiceProvider
from app.models.user import User
from app.services.notification_service import create_notification, log_activity
from app.utils.constants import VALID_ROLES
from app.utils.decorators import admin_required
from app.utils.pagination import paginate_items
from app.utils.permissions import get_provider_or_404

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/users")
@login_required
@admin_required
def users():
    role_filter = request.args.get("role", "").strip()
    q_text = request.args.get("q", "").strip()

    query = User.query
    if role_filter:
        query = query.filter_by(role=role_filter)
    if q_text:
        like = f"%{q_text}%"
        query = query.filter(
            db.or_(User.full_name.ilike(like), User.email.ilike(like))
        )

    user_list = query.order_by(User.created_at.desc()).all()
    return render_template(
        "admin/users.html",
        users=user_list,
        selected_role=role_filter,
        q=q_text,
        valid_roles=VALID_ROLES,
    )


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@login_required
@admin_required
def toggle_user_active(user_id: int):
    target = db.session.get(User, user_id)
    if not target:
        abort(404)
    if target.id == current_user.id:
        flash("You cannot deactivate your own admin session.", "warning")
        return redirect(url_for("admin.users"))

    target.is_active = not target.is_active
    state = "activated" if target.is_active else "deactivated"
    log_activity(
        current_user.id,
        "USER_STATUS_TOGGLED",
        "User",
        target.id,
        f"{state.title()} account for {target.email}",
    )
    db.session.commit()
    flash(f"User {target.email} {state}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/role", methods=["POST"])
@login_required
@admin_required
def update_user_role(user_id: int):
    target = db.session.get(User, user_id)
    if not target:
        abort(404)
    new_role = request.form.get("role", "")
    if new_role not in VALID_ROLES:
        flash("Invalid role selected.", "danger")
        return redirect(url_for("admin.users"))
    if target.id == current_user.id and new_role != "admin":
        flash("You cannot remove your own admin privileges.", "warning")
        return redirect(url_for("admin.users"))

    old_role = target.role
    target.role = new_role
    log_activity(
        current_user.id,
        "USER_ROLE_CHANGED",
        "User",
        target.id,
        f"Changed {target.email} role from {old_role} to {new_role}",
    )
    db.session.commit()
    flash(f"Updated {target.full_name}'s role to {new_role}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/products")
@login_required
@admin_required
def products():
    categories = ProductCategory.query.order_by(ProductCategory.name.asc()).all()
    catalog_products = Product.query.order_by(
        Product.brand.asc(), Product.name.asc()
    ).all()
    registered_products = RegisteredProduct.query.order_by(
        RegisteredProduct.created_at.desc()
    ).all()
    return render_template(
        "admin/products.html",
        categories=categories,
        catalog_products=catalog_products,
        registered_products=registered_products,
    )


@admin_bp.route("/categories/add", methods=["POST"])
@login_required
@admin_required
def add_category():
    name = (request.form.get("name") or "").strip()
    icon = (request.form.get("icon") or "bi-box-seam").strip()
    default_months = request.form.get("default_warranty_months", 12, type=int)
    description = (request.form.get("description") or "").strip()

    if not name:
        flash("Category name is required.", "warning")
        return redirect(url_for("admin.products"))

    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if ProductCategory.query.filter(
        db.or_(ProductCategory.name == name, ProductCategory.slug == slug)
    ).first():
        flash("That category already exists.", "warning")
        return redirect(url_for("admin.products"))

    cat = ProductCategory(
        name=name,
        slug=slug,
        icon=icon,
        default_warranty_months=max(1, default_months),
        description=description,
    )
    db.session.add(cat)
    db.session.flush()
    log_activity(
        current_user.id,
        "CATEGORY_CREATED",
        "ProductCategory",
        cat.id,
        f"Added product category '{name}'",
    )
    db.session.commit()
    flash(f"Category '{name}' created.", "success")
    return redirect(url_for("admin.products"))


@admin_bp.route("/catalog/add", methods=["POST"])
@login_required
@admin_required
def add_catalog_product():
    category_id = request.form.get("category_id", type=int)
    name = (request.form.get("name") or "").strip()
    brand = (request.form.get("brand") or "").strip()
    model_number = (request.form.get("model_number") or "").strip()
    default_months = request.form.get("default_warranty_months", 12, type=int)

    if not category_id or not name or not brand or not model_number:
        flash("Please complete all master product fields.", "warning")
        return redirect(url_for("admin.products"))

    item = Product(
        category_id=category_id,
        name=name,
        brand=brand,
        model_number=model_number,
        default_warranty_months=max(1, default_months),
    )
    db.session.add(item)
    db.session.flush()
    log_activity(
        current_user.id,
        "CATALOG_PRODUCT_ADDED",
        "Product",
        item.id,
        f"Added master product '{brand} {name} ({model_number})'",
    )
    db.session.commit()
    flash(f"Added '{brand} {name}' to master catalog.", "success")
    return redirect(url_for("admin.products"))


@admin_bp.route("/providers")
@login_required
@admin_required
def providers():
    provider_list = ServiceProvider.query.order_by(
        ServiceProvider.is_verified.asc(), ServiceProvider.company_name.asc()
    ).all()
    return render_template("admin/providers.html", providers=provider_list)


@admin_bp.route("/providers/<int:provider_id>/verify", methods=["POST"])
@login_required
@admin_required
def toggle_provider_verify(provider_id: int):
    sp = get_provider_or_404(provider_id, current_user, require_verified_or_admin=False)
    sp.is_verified = not sp.is_verified
    label = "verified" if sp.is_verified else "unverified"
    if sp.user_id:
        create_notification(
            sp.user_id,
            f"Service Center {label.title()}",
            f"Your workshop '{sp.company_name}' has been marked as {label} by an administrator.",
            category="system",
        )
    log_activity(
        current_user.id,
        "PROVIDER_VERIFIED" if sp.is_verified else "PROVIDER_UNVERIFIED",
        "ServiceProvider",
        sp.id,
        f"{label.title()} provider {sp.company_name}",
    )
    db.session.commit()
    flash(f"{sp.company_name} marked as {label}.", "success")
    return redirect(url_for("admin.providers"))


@admin_bp.route("/claims")
@login_required
@admin_required
def claims():
    status_filter = request.args.get("status", "").strip()
    q = Claim.query
    if status_filter:
        q = q.filter_by(status=status_filter)
    claim_list = q.order_by(Claim.submitted_at.desc()).all()
    all_providers = ServiceProvider.query.filter_by(is_verified=True).order_by(
        ServiceProvider.company_name.asc()
    ).all()
    return render_template(
        "admin/claims.html",
        claims=claim_list,
        providers=all_providers,
        selected_status=status_filter,
    )


@admin_bp.route("/activity-logs")
@login_required
@admin_required
def activity_logs():
    action_filter = request.args.get("action", "").strip()
    q = ActivityLog.query
    if action_filter:
        q = q.filter(ActivityLog.action.ilike(f"%{action_filter}%"))
    logs = q.order_by(ActivityLog.created_at.desc()).limit(200).all()
    return render_template(
        "admin/activity_logs.html", logs=logs, action_filter=action_filter
    )


@admin_bp.route("/api/overview")
@login_required
@admin_required
def api_overview():
    """Return platform-wide metrics for administrators."""
    return jsonify({
        "users": User.query.count(),
        "registered_products": RegisteredProduct.query.count(),
        "claims": Claim.query.count(),
        "providers_total": ServiceProvider.query.count(),
        "providers_verified": ServiceProvider.query.filter_by(is_verified=True).count(),
    })


@admin_bp.route("/api/activity-logs")
@login_required
@admin_required
def api_activity_logs():
    """Return paginated JSON audit log entries filtered by optional action query."""
    action_filter = request.args.get("action", "").strip()
    q = ActivityLog.query
    if action_filter:
        q = q.filter(ActivityLog.action.ilike(f"%{action_filter}%"))
    rows = q.order_by(ActivityLog.created_at.desc()).all()
    page_data = paginate_items(rows, page=request.args.get("page", 1), per_page=request.args.get("per_page", 20))
    return jsonify({
        "page": page_data["page"],
        "total": page_data["total"],
        "total_pages": page_data["total_pages"],
        "items": [
            {
                "id": log.id,
                "action": log.action,
                "entity_type": log.entity_type,
                "description": log.description,
            }
            for log in page_data["items"]
        ],
    })
