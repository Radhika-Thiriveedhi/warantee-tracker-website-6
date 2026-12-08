# Data Export & File Upload Security

- **Spreadsheet Formula Neutralization**: `report_service.py` routes all CSV headers and rows through `sanitize_csv_cell` (`app/utils/validators.py`) to neutralize leading `=`, `+`, `-`, `@`, `\t`, and `\r` characters.
- **Upload Storage Isolation**: Uploaded documents receive random 12-char hex prefixes and are verified inside `UPLOAD_FOLDER` via `resolve_upload_path`.

## Runtime Export Folders
- Generated CSV and PDF artifacts are archived under gitignored subdirectories (`exports/warranty_reports/`, `exports/claim_reports/`, `exports/service_reports/`).

