"""Blueprint registration helper for ClaimMate."""


def register_blueprints(app):
    """Register all application route blueprints."""
    from app.routes.admin_routes import admin_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.claim_routes import claim_bp
    from app.routes.dashboard_routes import dashboard_bp
    from app.routes.document_routes import document_bp
    from app.routes.home_routes import home_bp
    from app.routes.notification_routes import notification_bp
    from app.routes.product_routes import product_bp
    from app.routes.profile_routes import profile_bp
    from app.routes.report_routes import report_bp
    from app.routes.service_provider_routes import provider_bp
    from app.routes.service_record_routes import service_record_bp
    from app.routes.warranty_routes import warranty_bp

    app.register_blueprint(home_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(warranty_bp)
    app.register_blueprint(document_bp)
    app.register_blueprint(claim_bp)
    app.register_blueprint(provider_bp)
    app.register_blueprint(service_record_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(report_bp)
    app.register_blueprint(admin_bp)
