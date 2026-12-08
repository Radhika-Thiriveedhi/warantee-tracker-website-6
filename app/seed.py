"""Realistic seed data generator for ClaimMate first-run and demo setups."""

from datetime import date, timedelta
import os
from flask import current_app
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from extensions import db
from app.models.activity_log import ActivityLog
from app.models.claim import Claim
from app.models.claim_status_history import ClaimStatusHistory
from app.models.customer_profile import CustomerProfile
from app.models.document import Document
from app.models.notification import Notification
from app.models.product import Product
from app.models.product_category import ProductCategory
from app.models.registered_product import RegisteredProduct
from app.models.service_provider import ServiceProvider
from app.models.service_record import ServiceRecord
from app.models.user import User
from app.models.warranty import Warranty
from app.utils.constants import (
    CLAIM_STATUS_APPROVED,
    CLAIM_STATUS_IN_PROGRESS,
    CLAIM_STATUS_RESOLVED,
    CLAIM_STATUS_SUBMITTED,
    CLAIM_STATUS_UNDER_REVIEW,
    ROLE_ADMIN,
    ROLE_CUSTOMER,
    ROLE_PROVIDER,
)
from app.utils.date_helpers import calculate_expiry_date


def _create_sample_invoice_pdf(upload_root: str, filename: str, title: str, lines: list[str]) -> tuple[str, int]:
    """Generate a real downloadable sample PDF invoice/certificate on disk."""
    sub_dir = os.path.join(upload_root, "invoices")
    os.makedirs(sub_dir, exist_ok=True)
    full_path = os.path.join(sub_dir, filename)
    c = canvas.Canvas(full_path, pagesize=letter)
    c.setFillColor(colors.HexColor("#245943"))
    c.rect(40, 720, 532, 42, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(54, 736, f"ClaimMate Verified Purchase Record — {title}")

    c.setFillColor(colors.HexColor("#1F1D1A"))
    c.setFont("Helvetica", 11)
    y = 685
    for line in lines:
        c.drawString(54, y, line)
        y -= 22

    c.setStrokeColor(colors.HexColor("#DDD6C8"))
    c.line(54, y - 10, 558, y - 10)
    c.setFont("Helvetica-Oblique", 9)
    c.setFillColor(colors.HexColor("#615B52"))
    c.drawString(54, y - 30, "Stored securely in ClaimMate Document Vault for warranty claim verification.")
    c.save()
    return f"invoices/{filename}", os.path.getsize(full_path)


def seed_demo_data(force: bool = False) -> bool:
    """Populate realistic categories, catalog items, users, products, claims, and logs."""
    if not force and User.query.first() is not None:
        return False

    # 1. Categories
    categories_data = [
        ("Laptops & Computers", "laptops-computers", "bi-laptop", 24, "Laptops, desktops, workstations, and monitors"),
        ("Smartphones & Tablets", "smartphones-tablets", "bi-phone", 12, "Phones, e-readers, and tablet devices"),
        ("Televisions & Audio", "televisions-audio", "bi-tv", 24, "OLED/QLED TVs, soundbars, and headphones"),
        ("Kitchen & Home Appliances", "kitchen-home-appliances", "bi-house-gear", 24, "Washers, dishwashers, vacuums, and mixers"),
        ("Cameras & Imaging", "cameras-imaging", "bi-camera", 12, "Mirrorless cameras, lenses, and tripods"),
        ("Smart Home & Networking", "smart-home-networking", "bi-router", 24, "Routers, NAS storage, thermostats, and security"),
    ]
    cat_map = {}
    for name, slug, icon, months, desc in categories_data:
        cat = ProductCategory(
            name=name,
            slug=slug,
            icon=icon,
            default_warranty_months=months,
            description=desc,
        )
        db.session.add(cat)
        db.session.flush()
        cat_map[slug] = cat

    # 2. Master Product Catalog
    catalog_items = [
        ("laptops-computers", "ThinkPad X1 Carbon Gen 12", "Lenovo", "21KC0042US", 24),
        ("laptops-computers", "MacBook Pro 14 M4", "Apple", "MX2H3LL/A", 12),
        ("smartphones-tablets", "iPhone 16 Pro", "Apple", "MYMG3LL/A", 12),
        ("smartphones-tablets", "Galaxy Tab S9", "Samsung", "SM-X710N", 12),
        ("televisions-audio", 'C4 55" 4K OLED TV', "LG", "OLED55C4PUA", 24),
        ("televisions-audio", "WH-1000XM5 Wireless Headphones", "Sony", "WH1000XM5/B", 12),
        ("kitchen-home-appliances", "V15 Detect Cordless Vacuum", "Dyson", "447000-01", 24),
        ("kitchen-home-appliances", "800 Series Dishwasher", "Bosch", "SHP78CM5N", 24),
        ("cameras-imaging", "X-T5 Mirrorless Body", "Fujifilm", "16782311", 12),
        ("smart-home-networking", "DiskStation DS923+ 4-Bay NAS", "Synology", "DS923+", 36),
    ]
    catalog_map = {}
    for slug, name, brand, model, months in catalog_items:
        item = Product(
            category_id=cat_map[slug].id,
            name=name,
            brand=brand,
            model_number=model,
            default_warranty_months=months,
        )
        db.session.add(item)
        db.session.flush()
        catalog_map[model] = item

    # 3. Users
    admin = User(
        full_name="Priya Nair",
        email="admin@claimmate.app",
        phone="+1 (512) 555-0190",
        role=ROLE_ADMIN,
        is_active=True,
    )
    admin.set_password("admin123")

    customer1 = User(
        full_name="Aarav Mehta",
        email="aarav.mehta@example.com",
        phone="+1 (512) 555-0142",
        role=ROLE_CUSTOMER,
        is_active=True,
    )
    customer1.set_password("customer123")

    customer2 = User(
        full_name="Hannah Lin",
        email="hannah.lin@example.com",
        phone="+1 (206) 555-0174",
        role=ROLE_CUSTOMER,
        is_active=True,
    )
    customer2.set_password("customer123")

    provider_user1 = User(
        full_name="Marcus Bennett",
        email="support@apexcareworkshop.com",
        phone="+1 (512) 555-0188",
        role=ROLE_PROVIDER,
        is_active=True,
    )
    provider_user1.set_password("provider123")

    provider_user2 = User(
        full_name="Elena Rostova",
        email="dispatch@metroappliance.com",
        phone="+1 (206) 555-0133",
        role=ROLE_PROVIDER,
        is_active=True,
    )
    provider_user2.set_password("provider123")

    provider_user3 = User(
        full_name="David Okafor",
        email="hello@craftsoundlab.com",
        phone="+1 (312) 555-0165",
        role=ROLE_PROVIDER,
        is_active=True,
    )
    provider_user3.set_password("provider123")

    db.session.add_all(
        [admin, customer1, customer2, provider_user1, provider_user2, provider_user3]
    )
    db.session.flush()

    db.session.add_all(
        [
            CustomerProfile(
                user_id=customer1.id,
                address_line1="742 Barton Springs Rd",
                city="Austin",
                state="TX",
                postal_code="78704",
                country="United States",
                reminder_days_before=30,
            ),
            CustomerProfile(
                user_id=customer2.id,
                address_line1="1918 Greenwood Ave N",
                city="Seattle",
                state="WA",
                postal_code="98103",
                country="United States",
                reminder_days_before=45,
            ),
        ]
    )

    sp1 = ServiceProvider(
        user_id=provider_user1.id,
        company_name="Apex Precision Care",
        contact_person="Marcus Bennett",
        email=provider_user1.email,
        phone=provider_user1.phone,
        specialization="Laptops, OLED Displays & Audio",
        supported_brands="Lenovo, Apple, LG, Sony, Dell",
        service_city="Austin",
        service_state="TX",
        address="1105 S Congress Ave, Suite B, Austin, TX",
        certification_number="TX-AUTH-88412",
        turnaround_days=4,
        rating=4.9,
        is_verified=True,
        is_available=True,
        bio="Authorized board-level laptop, display panel, and acoustic service workshop operating since 2018.",
    )
    sp2 = ServiceProvider(
        user_id=provider_user2.id,
        company_name="Metro Appliance Workshop",
        contact_person="Elena Rostova",
        email=provider_user2.email,
        phone=provider_user2.phone,
        specialization="Kitchen & Home Appliances, Vacuums",
        supported_brands="Bosch, Dyson, KitchenAid, Miele",
        service_city="Seattle",
        service_state="WA",
        address="412 Ballard Way NW, Seattle, WA",
        certification_number="WA-APP-50921",
        turnaround_days=3,
        rating=4.8,
        is_verified=True,
        is_available=True,
        bio="Certified in-home and bench repair technicians for major kitchen appliances and cordless vacuums.",
    )
    sp3 = ServiceProvider(
        user_id=provider_user3.id,
        company_name="Craft Sound & Camera Lab",
        contact_person="David Okafor",
        email=provider_user3.email,
        phone=provider_user3.phone,
        specialization="Cameras, Lenses & Studio Audio",
        supported_brands="Fujifilm, Sony, Canon, Nikon",
        service_city="Chicago",
        service_state="IL",
        address="830 W Fulton Market, Chicago, IL",
        certification_number="IL-OPT-33104",
        turnaround_days=6,
        rating=4.7,
        is_verified=False,
        is_available=True,
        bio="Boutique optical calibration and audio transducer repair lab awaiting final admin verification.",
    )
    db.session.add_all([sp1, sp2, sp3])
    db.session.flush()

    # 4. Registered Products & Warranties (relative to today so statuses stay realistic)
    today = date.today()

    p1 = RegisteredProduct(
        customer_id=customer1.id,
        product_id=catalog_map["21KC0042US"].id,
        category_id=cat_map["laptops-computers"].id,
        product_name="ThinkPad X1 Carbon Gen 12",
        brand="Lenovo",
        model_number="21KC0042US",
        serial_number="PF4X92K1-LEN",
        purchase_date=today - timedelta(days=240),
        purchase_price=1849.00,
        seller_name="Lenovo Direct Store",
        seller_location="lenovo.com",
        invoice_number="INV-LEN-90421",
        condition="New",
        notes="Primary work ultrabook — 32GB RAM / 1TB SSD configuration.",
    )
    p2 = RegisteredProduct(
        customer_id=customer1.id,
        product_id=catalog_map["OLED55C4PUA"].id,
        category_id=cat_map["televisions-audio"].id,
        product_name='C4 55" 4K OLED TV',
        brand="LG",
        model_number="OLED55C4PUA",
        serial_number="408KCVR99124",
        purchase_date=today - timedelta(days=150),
        purchase_price=1496.99,
        seller_name="Best Buy Austin",
        seller_location="Austin, TX",
        invoice_number="BBY-4481029",
        condition="New",
        notes="Living room wall-mounted OLED display.",
    )
    p3 = RegisteredProduct(
        customer_id=customer1.id,
        product_id=catalog_map["447000-01"].id,
        category_id=cat_map["kitchen-home-appliances"].id,
        product_name="V15 Detect Cordless Vacuum",
        brand="Dyson",
        model_number="447000-01",
        serial_number="DYS-V15-88210A",
        purchase_date=today - timedelta(days=716),  # Expiring in ~14 days on 24mo warranty!
        purchase_price=749.99,
        seller_name="Dyson Official",
        seller_location="dyson.com",
        invoice_number="DYS-771204",
        condition="New",
        notes="Includes laser fluffy optic cleaner head.",
    )
    p4 = RegisteredProduct(
        customer_id=customer1.id,
        product_id=catalog_map["WH1000XM5/B"].id,
        category_id=cat_map["televisions-audio"].id,
        product_name="WH-1000XM5 Wireless Headphones",
        brand="Sony",
        model_number="WH1000XM5/B",
        serial_number="SNY-XM5-552019",
        purchase_date=today - timedelta(days=410),  # Expired 12mo warranty
        purchase_price=398.00,
        seller_name="Crutchfield",
        seller_location="crutchfield.com",
        invoice_number="CRU-2025-1198",
        condition="New",
        notes="Travel ANC headphones in midnight black.",
    )
    p5 = RegisteredProduct(
        customer_id=customer2.id,
        product_id=catalog_map["SHP78CM5N"].id,
        category_id=cat_map["kitchen-home-appliances"].id,
        product_name="800 Series Dishwasher",
        brand="Bosch",
        model_number="SHP78CM5N",
        serial_number="BSH-FD0409-3318",
        purchase_date=today - timedelta(days=190),
        purchase_price=1249.00,
        seller_name="Albert Lee Appliance",
        seller_location="Seattle, WA",
        invoice_number="ALA-88231",
        condition="New",
        notes="Installed in kitchen remodel.",
    )
    p6 = RegisteredProduct(
        customer_id=customer2.id,
        product_id=catalog_map["16782311"].id,
        category_id=cat_map["cameras-imaging"].id,
        product_name="X-T5 Mirrorless Body",
        brand="Fujifilm",
        model_number="16782311",
        serial_number="FUJ-33A09184",
        purchase_date=today - timedelta(days=348),  # Expiring in ~17 days on 12mo warranty
        purchase_price=1699.00,
        seller_name="Glazer's Camera",
        seller_location="Seattle, WA",
        invoice_number="GLZ-59021",
        condition="New",
    )

    db.session.add_all([p1, p2, p3, p4, p5, p6])
    db.session.flush()

    w1 = Warranty(
        registered_product_id=p1.id,
        warranty_type="Manufacturer",
        provider_name="Lenovo Premier Support",
        policy_number="LEN-PREM-4402",
        start_date=p1.purchase_date,
        duration_months=24,
        expiry_date=calculate_expiry_date(p1.purchase_date, 24),
        coverage_details="On-site next-business-day parts, display, and motherboard repair.",
    )
    w1_ext = Warranty(
        registered_product_id=p1.id,
        warranty_type="Extended",
        provider_name="Lenovo Sealed Battery + Care",
        policy_number="LEN-EXT-8820",
        start_date=calculate_expiry_date(p1.purchase_date, 24),
        duration_months=12,
        expiry_date=calculate_expiry_date(p1.purchase_date, 36),
        is_extended=True,
        coverage_details="Additional 12 months extended hardware & battery replacement coverage.",
    )
    w2 = Warranty(
        registered_product_id=p2.id,
        warranty_type="Manufacturer",
        provider_name="LG Electronics USA",
        policy_number="LG-TV-2026-19",
        start_date=p2.purchase_date,
        duration_months=24,
        expiry_date=calculate_expiry_date(p2.purchase_date, 24),
        coverage_details="Covers OLED panel, mainboard, power supply, and HDMI controller.",
    )
    w3 = Warranty(
        registered_product_id=p3.id,
        warranty_type="Manufacturer",
        provider_name="Dyson Direct Warranty",
        policy_number="DYS-2YR-4470",
        start_date=p3.purchase_date,
        duration_months=24,
        expiry_date=calculate_expiry_date(p3.purchase_date, 24),
        coverage_details="Motor, battery pack, and cyclone assembly parts & labor.",
    )
    w4 = Warranty(
        registered_product_id=p4.id,
        warranty_type="Manufacturer",
        provider_name="Sony Standard Warranty",
        policy_number="SNY-12MO-552",
        start_date=p4.purchase_date,
        duration_months=12,
        expiry_date=calculate_expiry_date(p4.purchase_date, 12),
        coverage_details="1-year hardware defects and headband mechanism warranty.",
    )
    w5 = Warranty(
        registered_product_id=p5.id,
        warranty_type="Manufacturer",
        provider_name="Bosch Home Appliances",
        policy_number="BSH-800-914",
        start_date=p5.purchase_date,
        duration_months=24,
        expiry_date=calculate_expiry_date(p5.purchase_date, 24),
        coverage_details="Full 2-year appliance parts, drain pump, and control board labor.",
    )
    w6 = Warranty(
        registered_product_id=p6.id,
        warranty_type="Manufacturer",
        provider_name="Fujifilm North America",
        policy_number="FUJ-XT5-091",
        start_date=p6.purchase_date,
        duration_months=12,
        expiry_date=calculate_expiry_date(p6.purchase_date, 12),
        coverage_details="Sensor, shutter mechanism, and electronics coverage.",
    )
    for w in (w1, w1_ext, w2, w3, w4, w5, w6):
        w.sync_expiry_and_status()
        db.session.add(w)
    db.session.flush()

    # 5. Sample Stored Invoice PDFs
    upload_root = current_app.config["UPLOAD_FOLDER"]
    rel1, size1 = _create_sample_invoice_pdf(
        upload_root,
        "seed_lenovo_invoice.pdf",
        "Lenovo ThinkPad X1 Carbon",
        [
            f"Invoice Number: {p1.invoice_number}",
            f"Customer: {customer1.full_name} ({customer1.email})",
            f"Product: {p1.brand} {p1.product_name} ({p1.model_number})",
            f"Serial Number: {p1.serial_number}",
            f"Purchase Date: {p1.purchase_date.strftime('%d %b %Y')}",
            f"Purchase Price: ${p1.purchase_price:,.2f}",
            f"Seller: {p1.seller_name}",
        ],
    )
    rel2, size2 = _create_sample_invoice_pdf(
        upload_root,
        "seed_lg_oled_invoice.pdf",
        "LG C4 55 OLED TV",
        [
            f"Invoice Number: {p2.invoice_number}",
            f"Customer: {customer1.full_name} ({customer1.email})",
            f"Product: {p2.brand} {p2.product_name}",
            f"Serial Number: {p2.serial_number}",
            f"Purchase Date: {p2.purchase_date.strftime('%d %b %Y')}",
            f"Purchase Price: ${p2.purchase_price:,.2f}",
            f"Seller: {p2.seller_name}",
        ],
    )
    rel3, size3 = _create_sample_invoice_pdf(
        upload_root,
        "seed_bosch_invoice.pdf",
        "Bosch 800 Series Dishwasher",
        [
            f"Invoice Number: {p5.invoice_number}",
            f"Customer: {customer2.full_name} ({customer2.email})",
            f"Product: {p5.brand} {p5.product_name}",
            f"Serial Number: {p5.serial_number}",
            f"Purchase Date: {p5.purchase_date.strftime('%d %b %Y')}",
            f"Purchase Price: ${p5.purchase_price:,.2f}",
            f"Seller: {p5.seller_name}",
        ],
    )

    doc1 = Document(
        registered_product_id=p1.id,
        uploaded_by_id=customer1.id,
        document_type="Invoice",
        title="ThinkPad X1 Carbon — Lenovo Store Invoice",
        original_filename="lenovo_x1_invoice.pdf",
        stored_filename="seed_lenovo_invoice.pdf",
        file_path=rel1,
        mime_type="application/pdf",
        file_size_bytes=size1,
        notes="Original digital PDF receipt from Lenovo Direct.",
    )
    doc2 = Document(
        registered_product_id=p2.id,
        uploaded_by_id=customer1.id,
        document_type="Invoice",
        title="LG C4 OLED — Best Buy Receipt",
        original_filename="lg_c4_bestbuy_receipt.pdf",
        stored_filename="seed_lg_oled_invoice.pdf",
        file_path=rel2,
        mime_type="application/pdf",
        file_size_bytes=size2,
    )
    doc3 = Document(
        registered_product_id=p5.id,
        uploaded_by_id=customer2.id,
        document_type="Invoice",
        title="Bosch Dishwasher — Purchase Invoice",
        original_filename="bosch_dishwasher_invoice.pdf",
        stored_filename="seed_bosch_invoice.pdf",
        file_path=rel3,
        mime_type="application/pdf",
        file_size_bytes=size3,
    )
    db.session.add_all([doc1, doc2, doc3])
    db.session.flush()

    # 6. Claims & Histories
    c1 = Claim(
        claim_number="CLM-2026-0001",
        registered_product_id=p1.id,
        warranty_id=w1.id,
        customer_id=customer1.id,
        assigned_provider_id=sp1.id,
        claim_type="Repair",
        issue_category="Display / Screen",
        issue_title="Flickering display backlight at 45-degree hinge angle",
        issue_description="Display intermittently dims when adjusting lid angle beyond 45 degrees. External HDMI output remains steady, suggesting an internal eDP display cable wear.",
        priority="High",
        status=CLAIM_STATUS_RESOLVED,
        provider_decision="Accepted",
        estimated_cost=265.00,
        covered_amount=265.00,
        resolution_summary="Replaced eDP display ribbon harness and calibrated hinge tension under Lenovo Premier Support.",
    )
    c2 = Claim(
        claim_number="CLM-2026-0002",
        registered_product_id=p2.id,
        warranty_id=w2.id,
        customer_id=customer1.id,
        assigned_provider_id=sp1.id,
        claim_type="Repair",
        issue_category="Audio / Connectivity",
        issue_title="HDMI-2 eARC audio handshake drops every 20 minutes",
        issue_description="After firmware update, soundbar drops audio over HDMI 2 eARC until TV power-cycles. Certified Ultra High Speed cable already tested.",
        priority="Medium",
        status=CLAIM_STATUS_IN_PROGRESS,
        provider_decision="Accepted",
        estimated_cost=340.00,
        covered_amount=340.00,
    )
    c3 = Claim(
        claim_number="CLM-2026-0003",
        registered_product_id=p3.id,
        warranty_id=w3.id,
        customer_id=customer1.id,
        assigned_provider_id=sp2.id,
        claim_type="Replacement",
        issue_category="Battery / Power",
        issue_title="Click-in battery pack shuts off after 11 minutes in Auto mode",
        issue_description="Battery drops abruptly from 48% to 0% and flashes red 12 times. Charger LED works normally.",
        priority="Medium",
        status=CLAIM_STATUS_SUBMITTED,
        provider_decision="Pending",
    )
    c4 = Claim(
        claim_number="CLM-2026-0004",
        registered_product_id=p5.id,
        warranty_id=w5.id,
        customer_id=customer2.id,
        assigned_provider_id=sp2.id,
        claim_type="Repair",
        issue_category="Motor / Mechanical",
        issue_title="Error code E24 at end of rinse cycle",
        issue_description="Standing water remains below filter tray with E24 drain error. Drain hose and garbage disposal knockout verified clear.",
        priority="High",
        status=CLAIM_STATUS_UNDER_REVIEW,
        provider_decision="Accepted",
        estimated_cost=195.00,
        covered_amount=195.00,
    )
    db.session.add_all([c1, c2, c3, c4])
    db.session.flush()

    history_rows = [
        ClaimStatusHistory(claim_id=c1.id, old_status="", new_status=CLAIM_STATUS_SUBMITTED, changed_by_id=customer1.id, notes="Submitted display backlight claim."),
        ClaimStatusHistory(claim_id=c1.id, old_status=CLAIM_STATUS_SUBMITTED, new_status=CLAIM_STATUS_UNDER_REVIEW, changed_by_id=provider_user1.id, notes="Accepted by Apex Precision Care; eDP harness diagnostic scheduled."),
        ClaimStatusHistory(claim_id=c1.id, old_status=CLAIM_STATUS_UNDER_REVIEW, new_status=CLAIM_STATUS_APPROVED, changed_by_id=provider_user1.id, notes="Warranty coverage confirmed ($265.00 approved)."),
        ClaimStatusHistory(claim_id=c1.id, old_status=CLAIM_STATUS_APPROVED, new_status=CLAIM_STATUS_IN_PROGRESS, changed_by_id=provider_user1.id, notes="Replacement Lenovo eDP cable arrived at bench."),
        ClaimStatusHistory(claim_id=c1.id, old_status=CLAIM_STATUS_IN_PROGRESS, new_status=CLAIM_STATUS_RESOLVED, changed_by_id=provider_user1.id, notes="Display harness replaced and burn-in tested cleanly for 4 hours."),
        ClaimStatusHistory(claim_id=c2.id, old_status="", new_status=CLAIM_STATUS_SUBMITTED, changed_by_id=customer1.id, notes="Reported HDMI eARC dropout issue."),
        ClaimStatusHistory(claim_id=c2.id, old_status=CLAIM_STATUS_SUBMITTED, new_status=CLAIM_STATUS_UNDER_REVIEW, changed_by_id=provider_user1.id, notes="Accepted assignment; bench inspection verified HDMI mainboard fault."),
        ClaimStatusHistory(claim_id=c2.id, old_status=CLAIM_STATUS_UNDER_REVIEW, new_status=CLAIM_STATUS_APPROVED, changed_by_id=provider_user1.id, notes="LG OEM mainboard swap approved under 2-year warranty."),
        ClaimStatusHistory(claim_id=c2.id, old_status=CLAIM_STATUS_APPROVED, new_status=CLAIM_STATUS_IN_PROGRESS, changed_by_id=provider_user1.id, notes="Technician replacing main logic board; firmware QA in progress."),
        ClaimStatusHistory(claim_id=c3.id, old_status="", new_status=CLAIM_STATUS_SUBMITTED, changed_by_id=customer1.id, notes="Submitted battery replacement claim prior to warranty expiry."),
        ClaimStatusHistory(claim_id=c4.id, old_status="", new_status=CLAIM_STATUS_SUBMITTED, changed_by_id=customer2.id, notes="Submitted Bosch E24 drain inspection request."),
        ClaimStatusHistory(claim_id=c4.id, old_status=CLAIM_STATUS_SUBMITTED, new_status=CLAIM_STATUS_UNDER_REVIEW, changed_by_id=provider_user2.id, notes="Metro Appliance Workshop accepted job and reviewing pump impeller stock."),
    ]
    db.session.add_all(history_rows)

    # 7. Service Records
    sr1 = ServiceRecord(
        claim_id=c1.id,
        registered_product_id=p1.id,
        service_provider_id=sp1.id,
        performed_by_id=provider_user1.id,
        service_date=today - timedelta(days=32),
        service_type="Warranty Repair",
        diagnosis="Intermittent backlight loss caused by fatigued eDP flex trace near left hinge.",
        work_performed="Disassembled display bezel, installed OEM Lenovo eDP cable assembly, adjusted clutch torque, and verified 200 lid-cycle stress test.",
        parts_replaced="OEM eDP Display Cable (FRU 5C11K22910)",
        labor_cost=145.00,
        parts_cost=120.00,
        total_cost=265.00,
        covered_by_warranty=True,
        technician_name="Marcus Bennett",
        warranty_on_repair_days=180,
        completion_notes="Device passed full hardware diagnostics with zero flicker.",
    )
    db.session.add(sr1)

    # 8. Notifications & Activity Logs
    db.session.add_all(
        [
            Notification(
                user_id=customer1.id,
                title="Warranty Expiring Soon: Dyson V15 Detect",
                message="Your Dyson V15 Detect manufacturer warranty expires in 14 days. You have an open replacement claim (CLM-2026-0003) already logged.",
                category="warranty_expiring",
                link_url=f"/warranties/{w3.id}",
                is_read=False,
            ),
            Notification(
                user_id=customer1.id,
                title="Claim CLM-2026-0002: In Progress",
                message="Apex Precision Care started replacing the HDMI mainboard on your LG C4 55\" OLED TV.",
                category="claim_update",
                link_url=f"/claims/{c2.id}",
                is_read=False,
            ),
            Notification(
                user_id=provider_user2.id,
                title="New Claim Assigned: CLM-2026-0003",
                message="Aarav Mehta requested a Dyson V15 Detect battery replacement.",
                category="claim_assigned",
                link_url=f"/claims/{c3.id}",
                is_read=False,
            ),
            Notification(
                user_id=admin.id,
                title="1 Service Center Awaiting Verification",
                message="Craft Sound & Camera Lab (Chicago, IL) registered and awaits admin verification.",
                category="system",
                link_url="/admin/providers",
                is_read=False,
            ),
            ActivityLog(
                user_id=customer1.id,
                action="PRODUCT_REGISTERED",
                entity_type="RegisteredProduct",
                entity_id=p1.id,
                description="Registered Lenovo ThinkPad X1 Carbon Gen 12 with 24-month Premier Support",
            ),
            ActivityLog(
                user_id=provider_user1.id,
                action="CLAIM_STATUS_UPDATED",
                entity_type="Claim",
                entity_id=c1.id,
                description="CLM-2026-0001: In Progress -> Resolved",
            ),
            ActivityLog(
                user_id=provider_user1.id,
                action="SERVICE_RECORD_ADDED",
                entity_type="ServiceRecord",
                entity_id=1,
                description="Logged Warranty Repair for Lenovo ThinkPad X1 Carbon Gen 12",
            ),
        ]
    )
    db.session.commit()
    return True
