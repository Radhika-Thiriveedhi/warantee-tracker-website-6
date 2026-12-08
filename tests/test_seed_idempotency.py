"""Verify demo data seeding is idempotent and cleanly populates core entities."""

import os
import tempfile
from app import create_app
from app.models.user import User
from app.seed import seed_demo_data
from extensions import db


def test_seed_demo_data_runs_once_when_not_forced():
    with tempfile.TemporaryDirectory() as tmp:
        fresh = create_app("testing")
        fresh.config["UPLOAD_FOLDER"] = os.path.join(tmp, "uploads")
        fresh.config["EXPORT_FOLDER"] = os.path.join(tmp, "exports")
        os.makedirs(fresh.config["UPLOAD_FOLDER"], exist_ok=True)
        with fresh.app_context():
            db.create_all()
            assert seed_demo_data(force=False) is True
            count_after_first = User.query.count()
            assert count_after_first >= 6
            assert seed_demo_data(force=False) is False
            assert User.query.count() == count_after_first
            db.drop_all()
