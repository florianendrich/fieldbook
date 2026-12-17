import datetime

import pytest

from database.models.booker import Booker
from database.models.booking import Booking
from database.models.booking_type import BookingType
from database.models.contact import Contact
from database.models.resource import Resource
from service import areas, booking_service
from service.errors import ConflictError, ValidationError

D = datetime.date(2026, 12, 14)


def _seed(session):
    resource = Resource(name="Platz 1")
    btype = BookingType(name="Training")
    session.add_all([resource, btype])
    session.flush()
    return resource, btype


def _booking(
    resource,
    btype,
    mask=areas.WHOLE,
    start=datetime.time(18, 0),
    end=datetime.time(20, 0),
):
    return Booking(
        resource_id=resource.id,
        areas_mask=mask,
        date=D,
        start_time=start,
        end_time=end,
        type_id=btype.id,
    )


def test_empty_db_no_conflicts(session):
    resource, btype = _seed(session)
    assert booking_service.find_conflicts(session, _booking(resource, btype)) == []


def test_detects_overlapping_booking(session):
    resource, btype = _seed(session)
    session.add(_booking(resource, btype))
    session.flush()
    conflicts = booking_service.find_conflicts(session, _booking(resource, btype))
    assert len(conflicts) == 1


def test_disjoint_area_no_conflict(session):
    resource, btype = _seed(session)
    session.add(_booking(resource, btype, mask=areas.HALF_1))
    session.flush()
    conflicts = booking_service.find_conflicts(
        session, _booking(resource, btype, mask=areas.HALF_2)
    )
    assert conflicts == []


def test_non_overlapping_time_no_conflict(session):
    resource, btype = _seed(session)
    session.add(_booking(resource, btype, start=datetime.time(18, 0), end=datetime.time(19, 0)))
    session.flush()
    assert booking_service.find_conflicts(
        session, _booking(resource, btype, start=datetime.time(19, 0), end=datetime.time(20, 0))
    ) == []


def test_ensure_no_conflict_raises(session):
    resource, btype = _seed(session)
    session.add(_booking(resource, btype))
    session.flush()
    with pytest.raises(ConflictError):
        booking_service.ensure_no_conflict(session, _booking(resource, btype))


def test_exclude_id_ignores_own_booking(session):
    resource, btype = _seed(session)
    existing = _booking(resource, btype)
    session.add(existing)
    session.flush()
    conflicts = booking_service.find_conflicts(
        session, _booking(resource, btype), exclude_id=existing.id
    )
    assert conflicts == []


def _data(resource, btype, **kw):
    defaults = dict(
        resource_id=resource.id,
        type_id=btype.id,
        areas_mask=15,
        date=D,
        start_time=datetime.time(18, 0),
        end_time=datetime.time(20, 0),
    )
    defaults.update(kw)
    return defaults


def test_create_booking(session):
    resource, btype = _seed(session)
    b = booking_service.create_booking(session, _data(resource, btype))
    assert b.id is not None
    assert b.show_public is True


def test_create_rejects_overlap(session):
    resource, btype = _seed(session)
    booking_service.create_booking(session, _data(resource, btype))
    with pytest.raises(ConflictError):
        booking_service.create_booking(session, _data(resource, btype))


def test_update_allows_own_slot(session):
    resource, btype = _seed(session)
    b = booking_service.create_booking(session, _data(resource, btype))
    booking_service.update_booking(session, b.id, _data(resource, btype, title="geändert"))
    assert booking_service.get_booking(session, b.id).title == "geändert"


def test_update_rejects_conflict_with_other(session):
    resource, btype = _seed(session)
    booking_service.create_booking(
        session,
        _data(resource, btype, start_time=datetime.time(18, 0), end_time=datetime.time(19, 0)),
    )
    b2 = booking_service.create_booking(
        session,
        _data(resource, btype, start_time=datetime.time(19, 0), end_time=datetime.time(20, 0)),
    )
    with pytest.raises(ConflictError):
        booking_service.update_booking(
            session,
            b2.id,
            _data(resource, btype, start_time=datetime.time(18, 30), end_time=datetime.time(20, 0)),
        )


def test_validation_rejects_bad_times(session):
    resource, btype = _seed(session)
    with pytest.raises(ValidationError):
        booking_service.create_booking(
            session,
            _data(resource, btype, start_time=datetime.time(20, 0), end_time=datetime.time(18, 0)),
        )


def test_validation_rejects_bad_mask(session):
    resource, btype = _seed(session)
    with pytest.raises(ValidationError):
        booking_service.create_booking(session, _data(resource, btype, areas_mask=0))


def test_validation_rejects_mask_incompatible_with_divisions(session):
    resource, btype = _seed(session)
    resource.divisions = "halves"
    session.flush()
    # A single quarter (Q1 = 1) is not a valid selection on a halves-only field.
    with pytest.raises(ValidationError):
        booking_service.create_booking(session, _data(resource, btype, areas_mask=1))


def test_validation_allows_whole_on_none_division(session):
    resource, btype = _seed(session)
    resource.divisions = "none"
    session.flush()
    b = booking_service.create_booking(session, _data(resource, btype, areas_mask=15))
    assert b.id is not None
    with pytest.raises(ValidationError):
        booking_service.create_booking(session, _data(resource, btype, areas_mask=3))


def test_delete_booking(session):
    resource, btype = _seed(session)
    b = booking_service.create_booking(session, _data(resource, btype))
    booking_service.delete_booking(session, b.id)
    assert booking_service.list_bookings_for_date(session, D) == []


def test_create_booking_with_booker_clears_manual_fields(session):
    resource, btype = _seed(session)
    booker = Booker(name="1. Mannschaft", size=25)
    contact = Contact(name="Max")
    booker.contacts = [contact]
    session.add_all([booker, contact])
    session.flush()

    b = booking_service.create_booking(
        session,
        _data(
            resource, btype, booker_id=booker.id, title="manuell", size=10, contacts=[contact.id]
        ),
    )
    assert b.booker_id == booker.id
    assert b.title is None
    assert b.size is None
    assert b.contacts == []


def test_create_booking_without_booker_stores_manual_fields(session):
    resource, btype = _seed(session)
    contact = Contact(name="Max")
    session.add(contact)
    session.flush()

    b = booking_service.create_booking(
        session, _data(resource, btype, title="Platzpflege", size=10, contacts=[contact.id])
    )
    assert b.booker_id is None
    assert b.title == "Platzpflege"
    assert b.size == 10
    assert [c.id for c in b.contacts] == [contact.id]
