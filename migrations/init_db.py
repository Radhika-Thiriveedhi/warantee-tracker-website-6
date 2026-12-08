"""Database initialization and lightweight schema migration helper."""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from extensions import db
from app.seed import seed_demo_data


def init_database(with_seed: bool = True):
    application = create_app("development")
    with application.app_context():
        db.create_all()
        if with_seed:
            seed_demo_data(force=False)
    print("ClaimMate SQLite database initialized cleanly.")


if __name__ == "__main__":
    init_database()
