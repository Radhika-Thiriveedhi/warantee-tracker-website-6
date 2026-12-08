"""End-to-end integration test from product registration through warranty extension and claim closure."""

from datetime import date
from extensions import db
from app.models.claim import Claim
from app.models.service_record import ServiceRecord
from tests.conftest import login_as


