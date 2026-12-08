# Contributing to ClaimMate

1. Create a focused feature or fix branch off `main`.
2. Reuse shared mixins in `app/forms/mixins.py`, helpers in `app/utils/`, and templates in `app/templates/partials/`.
3. Keep business logic inside `app/services/` with full docstring documentation and object-level permission checks.
4. Ensure `python scripts/check_quality.py`, `python scripts/verify_platform.py`, and `pytest -v` pass before opening a pull request.
