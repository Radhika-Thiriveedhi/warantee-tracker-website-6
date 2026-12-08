# Production Deployment Checklist

1. Set a high-entropy `SECRET_KEY` and configure `FLASK_ENV=production` in the environment.
2. Point `DATABASE_URL` to persistent storage and set `AUTO_SEED_DEMO_DATA=0`.
3. Terminate TLS at the reverse proxy so `SESSION_COOKIE_SECURE=True` applies on HTTPS requests.
4. Run `python scripts/check_quality.py`, `python scripts/verify_platform.py`, and `pytest -v` before deploying.
5. Periodically prune transient archives inside `exports/` on shared servers.
