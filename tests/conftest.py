"""Shared pytest fixtures for ClaimMate tests."""

from datetime import date
import os
import sys
import tempfile
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from extensions import db
from app.models.customer_profile import CustomerProfile
from app.models.product_category import ProductCategory
from app.models.service_provider import ServiceProvider
from app.models.user import User
from app.utils.constants import ROLE_ADMIN, ROLE_CUSTOMER, ROLE_PROVIDER


@pytest.fixture
def app():
    """Create isolated Flask app with in-memory DB and temporary upload/export dirs."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        application = create_app("testing")
        application.config["UPLOAD_FOLDER"] = os.path.join(tmp_dir, "uploads")
        application.config["EXPORT_FOLDER"] = os.path.join(tmp_dir, "exports")
        os.makedirs(application.config["UPLOAD_FOLDER"], exist_ok=True)
        os.makedirs(application.config["EXPORT_FOLDER"], exist_ok=True)

        with application.app_context():
            db.create_all()

            cat = ProductCategory(
                name="Laptops & Computers",
                slug="laptops-computers",
                icon="bi-laptop",
                default_warranty_months=24,
            )
            db.session.add(cat)

            customer = User(
                full_name="Test Customer",
                email="customer@test.com",
                role=ROLE_CUSTOMER,
                is_active=True,
            )
            customer.set_password("secret123")

            other_customer = User(
                full_name="Other Customer",
                email="other@test.com",
                role=ROLE_CUSTOMER,
                is_active=True,
            )
            other_customer.set_password("secret123")

            provider_user = User(
                full_name="Test Technician",
                email="provider@test.com",
                role=ROLE_PROVIDER,
                is_active=True,
            )
            provider_user.set_password("secret123")

            admin = User(
                full_name="Test Admin",
                email="admin@test.com",
                role=ROLE_ADMIN,
                is_active=True,
            )
            admin.set_password("admin123")

            db.session.add_all([customer, other_customer, provider_user, admin])
            db.session.flush()

            db.session.add(CustomerProfile(user_id=customer.id))
            sp = ServiceProvider(
                user_id=provider_user.id,
                company_name="Test Repair Lab",
                contact_person="Test Technician",
                email="provider@test.com",
                phone="555-0199",
                specialization="Laptops & Computers",
                supported_brands="Lenovo, Dell, Apple",
                service_city="Austin",
                is_verified=True,
                is_available=True,
            )
            db.session.add(sp)
            db.session.commit()

            yield application

            db.session.remove()
            db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def login_as(client, email: str, password: str):
    return client.post(
        "/auth/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )
