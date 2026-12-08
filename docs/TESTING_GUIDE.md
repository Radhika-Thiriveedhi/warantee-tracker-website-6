# Testing & Quality Verification Guide

## Commands
- `python scripts/check_quality.py` — Compile check and hygiene verification across all tracked files.
- `python scripts/verify_platform.py` — Bootstraps Flask test app, verifies all 13 blueprints, and asserts HTTP 200 across public/API routes.
- `pytest -v` — Runs unit, service, RBAC, security header, export formula defense, and E2E tests against an isolated SQLite in-memory database.

## Coverage Status
All automated unit, API, security header, formula defense, and E2E lifecycle suites run cleanly on CI.
