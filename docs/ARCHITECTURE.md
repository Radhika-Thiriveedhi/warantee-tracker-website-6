# ClaimMate System Architecture

## Layered Design
- **Blueprints (`app/routes/`)**: 13 domain blueprints handling HTTP endpoints, CSRF forms, role decorators, and JSON diagnostic APIs.
- **Services (`app/services/`)**: Business logic for product registration, warranty extension calculation, SLA-tracked claims, document archival, expiry reminders, and PDF/CSV reports.
- **Utilities (`app/utils/`)**: Centralized RBAC permission helpers, input/CSV sanitizers, path-traversal guards, date calculations, pagination, and ReportLab table formatting.
- **Models (`app/models/`)**: 13 SQLAlchemy models with cascade integrity and indexed foreign keys.
