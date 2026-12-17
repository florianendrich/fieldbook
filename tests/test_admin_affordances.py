import datetime

import pytest

from database import database_controller
from database.models.booker import Booker
from database.models.booking import Booking
from database.models.booking_series import BookingSeries
from database.models.booking_type import BookingType
from database.models.resource import Resource
from service import auth_service

D = datetime.date(2026, 12, 14)
PASSWORD = "secret1234"


@pytest.fixture(autouse=True)
def _reset_limiter():
    auth_service.reset_attempts()
    yield
    auth_service.reset_attempts()


def _login(client):
    auth_service.create_user(database_controller.session, "admin@example.com", PASSWORD)
    client.post("/login", data={"email": "admin@example.com", "password": PASSWORD})


def _seed(resource_divisions="quarters"):
    session = database_controller.session
    resource = Resource(name="Platz 1", divisions=resource_divisions)
    btype = BookingType(name="Training", color="#123456")
    session.add_all([resource, btype])
    session.flush()
    return resource, btype


def _add_booking(resource, btype, show_public=True, series_id=None, booker_id=None):
    session = database_controller.session
    booking = Booking(
        resource_id=resource.id,
        areas_mask=15,
        date=D,
        start_time=datetime.time(18, 0),
        end_time=datetime.time(20, 0),
        type_id=btype.id,
        show_public=show_public,
        internal_note="GEHEIM-INTERN",
        series_id=series_id,
        booker_id=booker_id,
    )
    session.add(booking)
    session.commit()
    return booking


def test_admin_day_shows_private_booking_and_edit_link(client):
    resource, btype = _seed()
    booking = _add_booking(resource, btype, show_public=False)

    # Public: private booking hidden.
    assert booking.title is None
    html = client.get(f"/day/{D.isoformat()}").get_data(as_text=True)
    assert f"/admin/bookings/{booking.id}/edit" not in html

    # Admin: private booking visible, links to edit.
    _login(client)
    html = client.get(f"/day/{D.isoformat()}").get_data(as_text=True)
    assert f"/admin/bookings/{booking.id}/edit" in html
    assert "timeline-block-private" in html


def test_admin_day_has_create_affordance(client):
    _seed()
    _login(client)
    html = client.get(f"/day/{D.isoformat()}").get_data(as_text=True)
    assert "day-body-admin" in html
    assert "data-new-url" in html


def test_public_day_has_no_create_affordance(client):
    _seed()
    html = client.get(f"/day/{D.isoformat()}").get_data(as_text=True)
    assert "day-body-admin" not in html
    assert "data-new-url" not in html


def test_admin_day_block_shows_booker(client):
    resource, btype = _seed()
    session = database_controller.session
    booker = Booker(name="1. Mannschaft")
    session.add(booker)
    session.flush()
    _add_booking(resource, btype, booker_id=booker.id)

    _login(client)
    html = client.get(f"/day/{D.isoformat()}").get_data(as_text=True)
    assert "block-sub" in html
    assert "1. Mannschaft" in html


def test_new_booking_prefills_resource_date_start(client):
    resource, _btype = _seed()
    _login(client)
    html = client.get(
        f"/admin/bookings/new?date={D.isoformat()}&resource_id={resource.id}&start=18:30"
    ).get_data(as_text=True)
    assert f'value="{resource.id}"' in html
    assert f'value="{D.isoformat()}"' in html
    assert 'value="18:30"' in html  # start time
    assert 'value="20:00"' in html  # start + 90 min default duration


def test_delete_series_booking_skips_instead_of_hard_delete(client):
    resource, btype = _seed()
    series = BookingSeries(
        resource_id=resource.id,
        areas_mask=15,
        type_id=btype.id,
        weekday=0,
        start_date=D,
        end_date=D,
        start_time=datetime.time(18, 0),
        end_time=datetime.time(20, 0),
        interval=1,
    )
    session = database_controller.session
    session.add(series)
    session.flush()
    booking = _add_booking(resource, btype, series_id=series.id)

    _login(client)
    resp = client.post(f"/admin/bookings/{booking.id}/delete", follow_redirects=False)
    assert resp.status_code == 302

    session.expire_all()
    reloaded = session.get(Booking, booking.id)
    assert reloaded is not None  # still exists (skipped, not deleted)
    assert reloaded.recurrence_status == "cancelled"
