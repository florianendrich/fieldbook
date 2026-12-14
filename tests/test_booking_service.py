import datetime

import pytest

from database.models.booking import Booking
from database.models.booking_type import BookingType
from database.models.resource import Resource
from service import areas, booking_service
from service.errors import ConflictError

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
