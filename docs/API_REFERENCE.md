# ClaimMate JSON API Reference

| Endpoint | Auth Scope | Purpose |
| --- | --- | --- |
| `GET /health` | Public | Application liveness check |
| `GET /api/stats` | Public | Non-sensitive category and partner readiness summary |
| `GET /warranties/api/calculate` | Public | Live calendar expiry calculator |
| `GET /products/api/list` | Authenticated | Scoped registered product inventory |
| `GET /warranties/api/list` | Authenticated | Scoped warranties ordered by upcoming expiry |
| `GET /warranties/api/health-score` | Authenticated | Portfolio warranty readiness score (0–100) |
| `GET /claims/api/list` | Authenticated | Scoped claims with SLA status metadata |
| `GET /documents/api/list` | Authenticated | Accessible document inventory |
| `GET /providers/api/list` | Authenticated | Verified repair partners directory |
| `GET /service-history/api/list` | Authenticated | Repair and maintenance log entries |
| `GET /notifications/unread-count` | Authenticated | Unread alert badge counter |
| `GET /admin/api/overview` | Admin Only | Platform-wide operational metrics |

## Status Codes
- All authenticated endpoints enforce Flask-Login redirects (`302`) for anonymous requests and `403` for cross-tenant object access.
