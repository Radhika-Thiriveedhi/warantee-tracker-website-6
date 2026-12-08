# ClaimMate – Warranty and Product Claim Management System

ClaimMate is a full-stack web application built with **Python Flask**, **SQLite / SQLAlchemy**, **Bootstrap 5**, and **Chart.js** where customers register purchased products, store invoices and warranty certificates, track active/expiring/expired warranties, and submit repair or replacement claims directly to authorized service centers.

---

## Key Features & Roles

- **Customer Portal**
  - Register purchased products (brand, model, serial number, purchase date, price, retailer) with catalog quick-fill
  - Automatic warranty expiration math (supports standard manufacturer plans and stacked extended warranties)
  - Secure Invoice & Document Vault (upload, inline preview, and download PDF/image files)
  - Guided claim submission (`Repair`, `Replacement`, `Inspection`, `Refund`) with live warranty check and milestone progress tracking
  - Complete repair & service history log and warranty expiry notifications

- **Service Provider Desk**
  - View assigned claims, accept or decline assignments with reasons
  - Transition claims across `Submitted -> Under Review -> Approved -> In Progress -> Resolved`
  - Record detailed Service Reports (diagnosis, work performed, replaced parts, labor/parts cost, warranty coverage)

- **Administrator Console**
  - Manage user accounts and roles
  - Verify service centers and monitor repair workload
  - Maintain product categories and master catalog models
  - Assign/reassign claims, audit system activity logs, and export CSV/PDF reports

- **Humanized Design System**
  - Warm ivory & stone surfaces (`#FAF7F2`, `#F3EFE6`), deep espresso ink (`#1F1D1A`), forest sage (`#245943`), and warm terracotta (`#C45D35`) — crafted without cold generic blue styling.

---

## Quickstart

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python run.py
```
On first startup, ClaimMate automatically initializes `instance/claimmate.db` and seeds realistic demo users, products, warranties, sample PDF invoices, claims, and service records.

Open **`http://127.0.0.1:5000`** in your browser.

---

## Pre-Configured Demo Accounts

| Role | Email | Password |
|---|---|---|
| **Customer** | `aarav.mehta@example.com` | `customer123` |
| **Customer 2** | `hannah.lin@example.com` | `customer123` |
| **Service Provider** | `support@apexcareworkshop.com` | `provider123` |
| **Service Provider 2** | `dispatch@metroappliance.com` | `provider123` |
| **Administrator** | `admin@claimmate.app` | `admin123` |

---

## Running Tests

```bash
pytest -v
```

## Engineering & Verification Tooling
- **Automated Hygiene & Quality Gate**: `python scripts/check_quality.py`
- **Live Blueprint & Diagnostic Verification**: `python scripts/verify_platform.py`
- **Automated Test Suite**: `pytest -v`
- **Architecture & Security Guides**: See `docs/ARCHITECTURE.md`, `docs/RBAC_SECURITY.md`, and `docs/API_REFERENCE.md`.

---
Built and verified collaboratively across `@Radhika-Thiriveedhi`, `@23471a4392`, and `@Ramyasree1725`.
