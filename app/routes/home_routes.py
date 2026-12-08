"""Public landing, about, contact, and health routes."""

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user

from app.models.product_category import ProductCategory
from app.models.service_provider import ServiceProvider
from app.services.notification_service import log_activity

home_bp = Blueprint("home", __name__)


@home_bp.route("/")
def index():
    categories = ProductCategory.query.order_by(ProductCategory.name.asc()).all()
    featured_providers = (
        ServiceProvider.query.filter_by(is_verified=True, is_available=True)
        .order_by(ServiceProvider.rating.desc())
        .limit(3)
        .all()
    )
    return render_template(
        "index.html",
        categories=categories,
        featured_providers=featured_providers,
    )


@home_bp.route("/about")
def about():
    return render_template("about.html")


@home_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip()
        topic = (request.form.get("topic") or "General Support").strip()
        message = (request.form.get("message") or "").strip()
        if not name or not email or len(message) < 10:
            flash("Please provide your name, a valid email, and a short message (10+ characters).", "warning")
            return render_template("contact.html", form_data=request.form)

        log_activity(
            current_user.id if current_user.is_authenticated else None,
            "CONTACT_INQUIRY",
            "Support",
            None,
            f"Contact inquiry from {name} ({email}) — {topic}",
            commit=True,
        )
        flash(
            f"Thanks {name}! Our support desk received your message regarding '{topic}' and will reply to {email} shortly.",
            "success",
        )
        return redirect(url_for("home.contact"))

    return render_template("contact.html", form_data={})


@home_bp.route("/health")
def health():
    return jsonify({"status": "ok", "app": "ClaimMate"}), 200


@home_bp.route("/api/stats")
def api_stats():
    """Return non-sensitive platform catalog and partner readiness counts."""
    return jsonify({
        "service": "ClaimMate",
        "categories": ProductCategory.query.count(),
        "verified_providers": ServiceProvider.query.filter_by(is_verified=True).count(),
        "available_providers": ServiceProvider.query.filter_by(is_verified=True, is_available=True).count(),
    }), 200
