import datetime

from database.models.booker import Booker
from database.models.booking import Booking
from database.models.booking_type import BookingType
from database.models.contact import Contact
from database.models.resource import Resource
from service import public_queries, settings_service

D = datetime.date(2026, 12, 14)


def _make_booking(session, resource, btype, **kw):
    booking = Booking(
        resource_id=resource.id,
        areas_mask=15,
        date=D,
        start_time=datetime.time(18, 0),
        end_time=datetime.time(20, 0),
        type_id=btype.id,
        **kw,
    )
    session.add(booking)
    session.flush()
    return booking


def test_public_reads_live_from_booker(session):
    resource = Resource(name="Platz 1")
    btype = BookingType(name="Training")
    booker = Booker(name="1. Mannschaft", size=25)
    contact = Contact(name="Max")
    booker.contacts = [contact]
    session.add_all([resource, btype, booker, contact])
    session.flush()

    booking = _make_booking(session, resource, btype, booker_id=booker.id)
    settings = settings_service.get_settings(session)

    pub = public_queries.to_public(booking, settings, internal=True)
    assert pub.booker_name == "1. Mannschaft"
    assert pub.title is None
    assert pub.size == 25  # read live from booker


def test_public_uses_manual_when_no_booker(session):
    resource = Resource(name="Platz 1")
    btype = BookingType(name="Training")
    session.add_all([resource, btype])
    session.flush()

    booking = _make_booking(session, resource, btype, title="Platzpflege", size=10)
    settings = settings_service.get_settings(session)

    pub = public_queries.to_public(booking, settings, internal=True)
    assert pub.booker_name is None
    assert pub.title == "Platzpflege"
    assert pub.size == 10


def test_print_reads_live_contacts_from_booker(session):
    resource = Resource(name="Platz 1")
    btype = BookingType(name="Training")
    booker = Booker(name="1. Mannschaft", size=25)
    c1 = Contact(name="Max", phone="0151")
    c2 = Contact(name="Anna")
    booker.contacts = [c1, c2]
    session.add_all([resource, btype, booker, c1, c2])
    session.flush()

    booking = _make_booking(session, resource, btype, booker_id=booker.id)
    settings = settings_service.get_settings(session)

    item = public_queries.to_print(booking, settings, internal=True)
    assert item.contact_names == "Max, Anna"
    assert item.contact_phones == "0151"
    assert item.size == 25
