import datetime

import pytest

from database import database_controller
from database.models.booking import Booking
from database.models.booking_type import BookingType
from database.models.resource import Resource
from service import auth_service

D = datetime.date(2026, 12, 14)


@pytest.fixture(autouse=True)
def _reset_limiter():
    auth_service.reset_attempts()
    yield
    auth_service.reset_attempts()


def _seed_booking():
    session = database_controller.session
    resource = Resource(name="Platz 1")
    btype = BookingType(name="Training")
    session.add_all([resource, btype])
    session.flush()
    booking = Booking(
        resource_id=resource.id,
        areas_mask=15,
        date=D,
        start_time=datetime.time(18, 0),
        end_time=datetime.time(20, 0),
        type_id=btype.id,
        show_public=True,
        internal_note="GEHEIM",
        title="Training A",
    )
    session.add(booking)
    session.commit()
    return booking


def test_public_print_no_leak(client):
    _seed_booking()
    html = client.get(f"/print/{D.isoformat()}").get_data(as_text=True)
    assert "Öffentliche Version" in html
    assert "GEHEIM" not in html


def test_internal_print_has_internal_fields(client):
    _seed_booking()
    auth_service.create_user(database_controller.session, "admin@example.com", "secret1234")
    client.post("/login", data={"email": "admin@example.com", "password": "secret1234"})
    html = client.get(f"/admin/print/{D.isoformat()}").get_data(as_text=True)
    assert "Interne Version" in html
    assert "GEHEIM" in html
