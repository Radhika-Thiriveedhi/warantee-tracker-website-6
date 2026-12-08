"""Analytics dashboards and CSV/PDF export routes."""

from flask import Blueprint, abort, jsonify, render_template, send_file
from flask_login import current_user, login_required

from app.services.report_service import (
    build_analytics_summary,
    export_claim_report,
    export_service_report,
    export_warranty_report,
)

report_bp = Blueprint("reports", __name__, url_prefix="/reports")


@report_bp.route("/")
@login_required
def report_dashboard():
    summary = build_analytics_summary(current_user)
    return render_template("reports/report_dashboard.html", summary=summary)


@report_bp.route("/warranties")
@login_required
def warranty_report():
    summary = build_analytics_summary(current_user)
    return render_template("reports/warranty_report.html", summary=summary)


@report_bp.route("/claims")
@login_required
def claim_report():
    summary = build_analytics_summary(current_user)
    return render_template("reports/claim_report.html", summary=summary)


@report_bp.route("/services")
@login_required
def service_report():
    summary = build_analytics_summary(current_user)
    return render_template("reports/service_report.html", summary=summary)


@report_bp.route("/export/<string:report_type>/<string:fmt>")
@login_required
def export_report(report_type: str, fmt: str):
    fmt = fmt.lower()
    if fmt not in ("csv", "pdf"):
        abort(400)

    if report_type == "warranties":
        filepath = export_warranty_report(current_user, fmt=fmt)
    elif report_type == "claims":
        filepath = export_claim_report(current_user, fmt=fmt)
    elif report_type == "services":
        filepath = export_service_report(current_user, fmt=fmt)
    else:
        abort(404)

    mime = "application/pdf" if fmt == "pdf" else "text/csv"
    return send_file(filepath, as_attachment=True, mimetype=mime)


@report_bp.route("/api/summary")
@login_required
def summary_api():
    summary = build_analytics_summary(current_user)
    return jsonify(
        {
            "warranty_counts": summary["warranty_counts"],
            "claim_status_counts": summary["claim_status_counts"],
            "claim_type_counts": summary["claim_type_counts"],
            "category_counts": summary["category_counts"],
            "monthly_claims_labels": summary["monthly_claims_labels"],
            "monthly_claims_values": summary["monthly_claims_values"],
        }
    )
