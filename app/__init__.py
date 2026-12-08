"""Flask application factory and global extensions setup for ClaimMate."""

import os
from flask import Flask, render_template

from config import config_by_name
from extensions import csrf, db, login_manager
from app.utils.date_helpers import format_currency, format_date_human, format_days_label


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the ClaimMate Flask application."""
    env_name = config_name or os.environ.get("FLASK_ENV", "development")
    cfg = config_by_name.get(env_name, config_by_name["development"])

    flask_app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    flask_app.config.from_object(cfg)

    # Ensure required local runtime directories exist
    os.makedirs(flask_app.instance_path, exist_ok=True)
    for sub in ("invoices", "warranty_documents", "product_images", "claim_attachments"):
        os.makedirs(os.path.join(flask_app.config["UPLOAD_FOLDER"], sub), exist_ok=True)
    for sub in ("warranty_reports", "claim_reports", "service_reports"):
        os.makedirs(os.path.join(flask_app.config["EXPORT_FOLDER"], sub), exist_ok=True)

    # Initialize Flask extensions
    db.init_app(flask_app)
    login_manager.init_app(flask_app)
    csrf.init_app(flask_app)

    # Import models so SQLAlchemy registers metadata
    with flask_app.app_context():
        from app import models as _models  # noqa: F401
        db.create_all()
        if flask_app.config.get("AUTO_SEED_DEMO_DATA", False):
            from app.seed import seed_demo_data

            seed_demo_data(force=False)

    # Register blueprints
    from app.routes import register_blueprints

    register_blueprints(flask_app)

    # Register Jinja2 template filters & globals
    flask_app.jinja_env.filters["human_date"] = format_date_human
    flask_app.jinja_env.filters["currency"] = format_currency
    flask_app.jinja_env.filters["days_label"] = format_days_label

    @flask_app.after_request
    def apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        return response

    # Error handlers
    @flask_app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @flask_app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @flask_app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # CLI helper command
    @flask_app.cli.command("seed")
    def cli_seed():
        """Seed realistic demo data into the SQLite database."""
        from app.seed import seed_demo_data

        seeded = seed_demo_data(force=False)
        print("Demo data seeded." if seeded else "Database already contains records.")

    return flask_app
