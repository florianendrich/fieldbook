import datetime

import pytest

from database import database_controller
from database.models.booker import Booker
from database.models.booking import Booking
from database.models.booking_type import BookingType
from database.models.contact import Contact
from database.models.resource import Resource
from service import auth_service

D = datetime.date(2026, 12, 14)


@pytest.fixture(autouse=True)
def _reset_limiter():
    auth_service.reset_attempts()
    yield
    auth_service.reset_attempts()


def _seed():
    session = database_controller.session
    resource = Resource(name="Platz 1")
    btype = BookingType(name="Training", color="#123456")
    session.add_all([resource, btype])
    session.flush()
    return resource, btype


def _add_booking(resource, btype, **kw):
    defaults = dict(
        resource_id=resource.id,
        areas_mask=15,
        date=D,
        start_time=datetime.time(18, 0),
        end_time=datetime.time(20, 0),
        type_id=btype.id,
        show_public=True,
        internal_note="GEHEIM-INTERN",
        public_note="Öffentlicher Hinweis",
        title="Training A",
    )
    defaults.update(kw)
    session = database_controller.session
    booking = Booking(**defaults)
    session.add(booking)
    session.commit()
    return booking


def test_public_day_does_not_leak_internal_note(client):
    resource, btype = _seed()
    _add_booking(resource, btype)
    html = client.get(f"/day/{D.isoformat()}").get_data(as_text=True)
    assert "Training" in html
    assert "GEHEIM-INTERN" not in html


def test_public_detail_hides_internal_fields(client):
    resource, btype = _seed()
    booking = _add_booking(resource, btype)
    html = client.get(f"/booking/{booking.id}").get_data(as_text=True)
    assert "Öffentlicher Hinweis" in html
    assert "GEHEIM-INTERN" not in html


def test_non_public_booking_404(client):
    resource, btype = _seed()
    booking = _add_booking(resource, btype, show_public=False)
    assert client.get(f"/booking/{booking.id}").status_code == 404


def test_date_jump_present_on_all_calendar_views(client):
    needle = 'class="input js-date-jump"'
    assert needle in client.get(f"/day/{D.isoformat()}").get_data(as_text=True)
    assert needle in client.get(f"/week/{D.isoformat()}").get_data(as_text=True)
    assert needle in client.get(f"/month/{D.strftime('%Y-%m')}").get_data(as_text=True)


def test_week_view_keeps_requested_day(client):
    # 2026-11-01 is a Sunday; its Monday-start week begins 2026-10-26.
    # The date picker and view-tab links must keep the requested day, not
    # shift to the week's Monday.
    html = client.get("/week/2026-11-01").get_data(as_text=True)
    assert 'value="2026-11-01"' in html
    assert 'href="/day/2026-11-01"' in html
    assert 'href="/week/2026-11-01"' in html
    assert "26.10." in html
    assert "01.11.2026" in html


def test_month_view_preserves_anchor_day(client):
    html = client.get("/month/2026-11-15").get_data(as_text=True)
    assert 'value="2026-11-15"' in html
    assert 'href="/week/2026-11-15"' in html


def test_month_view_accepts_plain_month(client):
    html = client.get("/month/2026-11").get_data(as_text=True)
    assert 'value="2026-11-01"' in html


def test_month_navigation_clamps_day(client):
    assert 'href="/month/2026-02-28"' in client.get("/month/2026-01-31").get_data(as_text=True)
    assert 'href="/month/2026-02-28"' in client.get("/month/2026-03-31").get_data(as_text=True)


def test_public_day_hides_contact_details(client):
    session = database_controller.session
    resource = Resource(name="Platz 1")
    btype = BookingType(name="Training")
    session.add_all([resource, btype])
    session.flush()

    contact = Contact(name="Max", phone="0151-SECRET")
    booker = Booker(name="1. Mannschaft")
    booker.contacts = [contact]
    session.add_all([contact, booker])
    session.flush()

    booking = Booking(
        resource_id=resource.id,
        areas_mask=15,
        date=D,
        start_time=datetime.time(18, 0),
        end_time=datetime.time(20, 0),
        type_id=btype.id,
        show_public=True,
        booker_id=booker.id,
        contact_id=contact.id,
    )
    session.add(booking)
    session.commit()

    html = client.get(f"/day/{D.isoformat()}").get_data(as_text=True)
    assert "1. Mannschaft" in html  # booker name is public by default
    assert "0151-SECRET" not in html  # phone never public by default
