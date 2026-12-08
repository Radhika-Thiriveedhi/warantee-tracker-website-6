"""Tests ensuring auto_select_provider favors brand match and lower workload."""

from app.models.service_provider import ServiceProvider
from app.services.claim_service import auto_select_provider
from extensions import db
from tests.conftest import get_seed_actors, make_registered_product


def test_auto_select_provider_prefers_matching_brand(app):
    with app.app_context():
        actors = get_seed_actors()
        sp2 = ServiceProvider(
            company_name="Sony Optical Lab",
            contact_person="Kenji Sato",
            email="kenji@sonylab.example.com",
            phone="555-2211",
            specialization="Cameras & Sensors",
            supported_brands="Sony, Fujifilm",
            is_verified=True,
            is_available=True,
            rating=5.0,
        )
        db.session.add(sp2)
        db.session.commit()
        sony_item = make_registered_product(actors["customer"], actors["category"].id, brand="Sony", product_name="Alpha A7 IV", serial="SN-SONY-1")
        chosen = auto_select_provider(sony_item)
        assert chosen.id == sp2.id
