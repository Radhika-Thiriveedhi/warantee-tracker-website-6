# Changelog

## [2.0.0] - Engineering Quality & Modular Refactor
### Added
- Object-level permission helpers (`get_product_or_404`, `get_claim_or_404`, `get_document_or_404`) and REST diagnostic API endpoints across all blueprints.
- SLA priority target tracking (`app/utils/sla.py`), reusable pagination (`app/utils/pagination.py`), CSV spreadsheet formula sanitization, and shared ReportLab table builder.
- Automated CI pipeline (`.github/workflows/ci.yml`), `scripts/check_quality.py`, `scripts/verify_platform.py`, and technical architecture guides.
### Changed
- Eliminated duplicated WTForms fields, Jinja form partials, JS expiry calculators, and route lookup boilerplate.
- Standardized partner accreditation (`certification_number`) across schemas, forms, and views.

### QA & Regression Additions (@23471a4392)
- Added warranty parameter clamping, multi-policy precedence, claim reassignment recovery, SLA boundary, and responsive layout polish.

### Verification & Security Additions (@Ramyasree1725)
- Added UTF-8 CSV validation, admin log filtering, uppercase document normalization, unverified provider directory hiding, Chart.js canvas cleanup, and parameterized API authentication tests.

