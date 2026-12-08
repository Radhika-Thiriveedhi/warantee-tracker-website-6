"""WSGI / Flask CLI entry point for ClaimMate."""

import os
from dotenv import load_dotenv
from app import create_app

load_dotenv()
app = create_app(os.environ.get("FLASK_ENV", "development"))

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
