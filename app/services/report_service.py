"""Analytics aggregation and CSV/PDF export service."""

from collections import Counter
import csv
from datetime import datetime
import os
from flask import current_app
from app.utils.pdf_report import render_tabular_pdf

from app.models.claim import Claim
from app.models.registered_product import RegisteredProduct
from app.models.service_record import ServiceRecord
from app.models.warranty import Warranty
from app.services.notification_service import log_activity
from app.utils.constants import (
    CLAIM_STATUSES,
    WARRANTY_STATUS_ACTIVE,
    WARRANTY_STATUS_EXPIRED,
    WARRANTY_STATUS_EXPIRING,
)
from app.utils.date_helpers import format_currency, format_date_human
from app.utils.validators import sanitize_csv_cell


def build_analytics_summary(user=None) -> dict:
    """Compute platform or user-scoped product, warranty, claim, and service stats."""
    prod_q = RegisteredProduct.query
    claim_q = Claim.query
    service_q = ServiceRecord.query
    warranty_q = Warranty.query.join(RegisteredProduct)

    if user and user.is_customer:
        prod_q = prod_q.filter(RegisteredProduct.customer_id == user.id)
        claim_q = claim_q.filter(Claim.customer_id == user.id)
        warranty_q = warranty_q.filter(RegisteredProduct.customer_id == user.id)
        service_q = service_q.join(RegisteredProduct).filter(
            RegisteredProduct.customer_id == user.id
        )
    elif user and user.is_provider and user.service_provider:
        pid = user.service_provider.id
        claim_q = claim_q.filter(Claim.assigned_provider_id == pid)
        service_q = service_q.filter(ServiceRecord.service_provider_id == pid)
        assigned_prod_ids = [c.registered_product_id for c in claim_q.all()]
        prod_q = prod_q.filter(RegisteredProduct.id.in_(assigned_prod_ids or [-1]))
        warranty_q = warranty_q.filter(
            RegisteredProduct.id.in_(assigned_prod_ids or [-1])
        )

    products = prod_q.all()
    warranties = warranty_q.all()
    claims = claim_q.order_by(Claim.submitted_at.asc()).all()
    services = service_q.order_by(ServiceRecord.service_date.desc()).all()

    warranty_counts = Counter(
        {
            WARRANTY_STATUS_ACTIVE: 0,
            WARRANTY_STATUS_EXPIRING: 0,
            WARRANTY_STATUS_EXPIRED: 0,
        }
    )
    for w in warranties:
        warranty_counts[w.computed_status()] += 1

    claim_status_counts = Counter({s: 0 for s in CLAIM_STATUSES})
    claim_type_counts = Counter({"Repair": 0, "Replacement": 0, "Inspection": 0, "Refund": 0})
    monthly_claims = Counter()
    for c in claims:
        claim_status_counts[c.status] += 1
        claim_type_counts[c.claim_type] += 1
        if c.submitted_at:
            monthly_claims[c.submitted_at.strftime("%b %Y")] += 1

    category_counts = Counter()
    total_asset_value = 0.0
    for p in products:
        cat_label = p.category.name if p.category else "Other"
        category_counts[cat_label] += 1
        total_asset_value += float(p.purchase_price or 0.0)

    total_service_cost = sum(float(s.total_cost or 0.0) for s in services)
    warranty_covered_savings = sum(
        float(s.total_cost or 0.0) for s in services if s.covered_by_warranty
    )

    return {
        "total_products": len(products),
        "total_asset_value": round(total_asset_value, 2),
        "total_warranties": len(warranties),
        "active_warranties": warranty_counts[WARRANTY_STATUS_ACTIVE],
        "expiring_warranties": warranty_counts[WARRANTY_STATUS_EXPIRING],
        "expired_warranties": warranty_counts[WARRANTY_STATUS_EXPIRED],
        "warranty_counts": dict(warranty_counts),
        "total_claims": len(claims),
        "open_claims": sum(1 for c in claims if c.is_open),
        "resolved_claims": claim_status_counts.get("Resolved", 0),
        "claim_status_counts": dict(claim_status_counts),
        "claim_type_counts": dict(claim_type_counts),
        "category_counts": dict(category_counts),
        "monthly_claims_labels": list(monthly_claims.keys())[-6:],
        "monthly_claims_values": list(monthly_claims.values())[-6:],
        "total_services": len(services),
        "total_service_cost": round(total_service_cost, 2),
        "warranty_covered_savings": round(warranty_covered_savings, 2),
        "products": products,
        "warranties": warranties,
        "claims": claims,
        "services": services,
    }


def _export_dir(subfolder: str) -> str:
    root = current_app.config["EXPORT_FOLDER"]
    target = os.path.join(root, subfolder)
    os.makedirs(target, exist_ok=True)
    return target


def _write_csv(subfolder: str, prefix: str, headers: list[str], rows: list[list]) -> str:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(_export_dir(subfolder), f"{prefix}_{stamp}.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow([sanitize_csv_cell(h) for h in headers])
        for row in rows:
            writer.writerow([sanitize_csv_cell(c) for c in row])
    return path


def _write_pdf(subfolder: str, prefix: str, title: str, subtitle: str, headers: list[str], rows: list[list]) -> str:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(_export_dir(subfolder), f"{prefix}_{stamp}.pdf")
    return render_tabular_pdf(path, title, subtitle, headers, rows)


def export_warranty_report(user, fmt: str = "csv") -> str:
    data = build_analytics_summary(user)
    headers = [
        "Product",
        "Brand",
        "Serial Number",
        "Type",
        "Provider",
        "Start Date",
        "Duration (Mo)",
        "Expiry Date",
        "Days Left",
        "Status",
    ]
    rows = []
    for w in data["warranties"]:
        p = w.registered_product
        rows.append(
            [
                p.product_name,
                p.brand,
                p.serial_number,
                w.warranty_type,
                w.provider_name,
                format_date_human(w.start_date),
                w.duration_months,
                format_date_human(w.expiry_date),
                w.days_remaining(),
                w.computed_status(),
            ]
        )
    log_activity(user.id, "REPORT_EXPORTED", "WarrantyReport", None, f"Exported warranty report ({fmt.upper()})", commit=True)
    if fmt == "pdf":
        return _write_pdf(
            "warranty_reports",
            "warranty_report",
            "Warranty Coverage Report",
            f"Total Warranties: {len(rows)} · Active: {data['active_warranties']} · Expiring Soon: {data['expiring_warranties']}",
            headers,
            rows,
        )
    return _write_csv("warranty_reports", "warranty_report", headers, rows)


def export_claim_report(user, fmt: str = "csv") -> str:
    data = build_analytics_summary(user)
    headers = [
        "Claim #",
        "Product",
        "Customer",
        "Type",
        "Issue",
        "Priority",
        "Status",
        "Service Provider",
        "Est. Cost",
        "Submitted",
    ]
    rows = []
    for c in data["claims"]:
        rows.append(
            [
                c.claim_number,
                f"{c.registered_product.brand} {c.registered_product.product_name}",
                c.customer.full_name,
                c.claim_type,
                c.issue_title,
                c.priority,
                c.status,
                c.assigned_provider.company_name if c.assigned_provider else "Unassigned",
                format_currency(c.estimated_cost),
                format_date_human(c.submitted_at),
            ]
        )
    log_activity(user.id, "REPORT_EXPORTED", "ClaimReport", None, f"Exported claim report ({fmt.upper()})", commit=True)
    if fmt == "pdf":
        return _write_pdf(
            "claim_reports",
            "claim_report",
            "Product Claim Summary Report",
            f"Total Claims: {len(rows)} · Open: {data['open_claims']} · Resolved: {data['resolved_claims']}",
            headers,
            rows,
        )
    return _write_csv("claim_reports", "claim_report", headers, rows)


def export_service_report(user, fmt: str = "csv") -> str:
    data = build_analytics_summary(user)
    headers = [
        "Service Date",
        "Product",
        "Service Type",
        "Technician",
        "Diagnosis",
        "Parts Replaced",
        "Total Cost",
        "Warranty Covered",
    ]
    rows = []
    for s in data["services"]:
        rows.append(
            [
                format_date_human(s.service_date),
                f"{s.registered_product.brand} {s.registered_product.product_name}",
                s.service_type,
                s.technician_name or "—",
                s.diagnosis[:80],
                s.parts_replaced or "None",
                format_currency(s.total_cost),
                "Yes" if s.covered_by_warranty else "No",
            ]
        )
    log_activity(user.id, "REPORT_EXPORTED", "ServiceReport", None, f"Exported service report ({fmt.upper()})", commit=True)
    if fmt == "pdf":
        return _write_pdf(
            "service_reports",
            "service_report",
            "Service & Repair History Report",
            f"Total Records: {len(rows)} · Warranty Savings: {format_currency(data['warranty_covered_savings'])}",
            headers,
            rows,
        )
    return _write_csv("service_reports", "service_report", headers, rows)
