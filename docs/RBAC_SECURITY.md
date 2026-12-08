# ClaimMate RBAC & Security Controls

## Role Matrix
- **Customer (`customer`)**: Full CRUD over own registered products, warranties, documents, and submitted claims.
- **Service Provider (`provider`)**: Read/process access limited exclusively to assigned claims, attached artifacts, and repair logs.
- **Administrator (`admin`)**: Platform governance, user lifecycle management, service partner verification, and global metrics.

## Defense-in-Depth
- All lookups pass through `get_product_or_404`, `get_claim_or_404`, and `get_document_or_404` in `app/utils/permissions.py`.
- File uploads normalize filenames via Werkzeug `secure_filename` and guard path resolution with `resolve_upload_path`.
- Security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-Opener-Policy`) are enforced globally in `app/__init__.py`.
