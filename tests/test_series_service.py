import datetime
from types import SimpleNamespace

import pytest

from database.models.booker import Booker
from database.models.booking import Booking
from database.models.booking_type import BookingType
from database.models.contact import Contact
from database.models.holiday import Holiday
from database.models.resource import Resource
from service import booking_service, series_service
from service.errors import ValidationError

MON = datetime.date(2026, 12, 14)  # a Monday


def _seed(session):
    resource = Resource(name="Platz 1")
    btype = BookingType(name="Training")
    session.add_all([resource, btype])
    session.flush()
    return resource, btype


def _data(resource, btype, **kw):
    defaults = dict(
        resource_id=resource.id,
        type_id=btype.id,
        areas_mask=15,
        weekday=0,
        start_date=MON,
        end_date=MON + datetime.timedelta(days=14),
        start_time=datetime.time(18, 0),
        end_time=datetime.time(20, 0),
        interval=1,
    )
    defaults.update(kw)
    return defaults


def test_occurrence_dates_weekly():
    assert series_service.occurrence_dates(MON, MON + datetime.timedelta(days=14), 0, 1) == [
        MON,
        MON + datetime.timedelta(days=7),
        MON + datetime.timedelta(days=14),
    ]


def test_occurrence_dates_biweekly():
    end = MON + datetime.timedelta(days=28)
    assert series_service.occurrence_dates(MON, end, 0, 2) == [
        MON,
        MON + datetime.timedelta(days=14),
        MON + datetime.timedelta(days=28),
    ]


def test_occurrence_dates_starts_midweek():
    # start Wednesday → first occurrence is the following Monday
    start = MON + datetime.timedelta(days=2)
    assert series_service.occurrence_dates(start, MON + datetime.timedelta(days=14), 0, 1) == [
        MON + datetime.timedelta(days=7),
        MON + datetime.timedelta(days=14),
    ]


def test_create_series_materializes(session):
    resource, btype = _seed(session)
    series, created, skipped = series_service.create_series(session, _data(resource, btype))
    assert created == 3
    assert skipped == []
    assert len(series_service.list_occurrences(session, series.id)) == 3


def test_create_series_skips_conflicts(session):
    resource, btype = _seed(session)
    session.add(
        Booking(
            resource_id=resource.id,
            areas_mask=15,
            date=MON + datetime.timedelta(days=7),
            start_time=datetime.time(18, 0),
            end_time=datetime.time(20, 0),
            type_id=btype.id,
        )
    )
    session.flush()

    _series, created, skipped = series_service.create_series(session, _data(resource, btype))
    assert created == 2
    assert skipped == [(MON + datetime.timedelta(days=7), "conflict")]


def test_create_series_skips_holidays(session):
    resource, btype = _seed(session)
    session.add(
        Holiday(date=MON + datetime.timedelta(days=7), name="Test", kind="public", region="DE-BY")
    )
    session.flush()

    _series, created, skipped = series_service.create_series(session, _data(resource, btype))
    assert created == 2
    assert skipped == [(MON + datetime.timedelta(days=7), "holiday")]


def test_create_series_does_not_skip_school_holidays(session):
    resource, btype = _seed(session)
    session.add(
        Holiday(date=MON + datetime.timedelta(days=7), name="Ferien", kind="school", region="DE-BY")
    )
    session.flush()

    _series, created, skipped = series_service.create_series(session, _data(resource, btype))
    assert created == 3
    assert skipped == []


def test_preview_series_distinguishes_public_and_school_holidays(session):
    resource, btype = _seed(session)
    session.add_all(
        [
            Holiday(date=MON, name="Feiertag", kind="public", region="DE-BY"),
            Holiday(
                date=MON + datetime.timedelta(days=7), name="Ferien", kind="school", region="DE-BY"
            ),
        ]
    )
    session.flush()

    preview = {p["date"]: p for p in series_service.preview_series(session, _data(resource, btype))}
    assert preview[MON]["is_holiday"] is True
    assert preview[MON]["is_school_holiday"] is False
    assert preview[MON]["skip_holiday"] is True

    school_day = MON + datetime.timedelta(days=7)
    assert preview[school_day]["is_holiday"] is False
    assert preview[school_day]["is_school_holiday"] is True
    assert preview[school_day]["skip_holiday"] is False


def test_series_validation_rejects_bad_interval(session):
    resource, btype = _seed(session)
    with pytest.raises(ValidationError):
        series_service.create_series(session, _data(resource, btype, interval=5))


def test_cancel_occurrence_frees_slot(session):
    resource, btype = _seed(session)
    series, _created, _ = series_service.create_series(session, _data(resource, btype))
    occ = series_service.list_occurrences(session, series.id)[0]
    booking_service.cancel_booking(session, occ.id)

    candidate = SimpleNamespace(
        resource_id=resource.id,
        date=occ.date,
        start_time=occ.start_time,
        end_time=occ.end_time,
        areas_mask=occ.areas_mask,
    )
    assert booking_service.find_conflicts(session, candidate) == []


def test_create_series_copies_contacts_without_booker(session):
    resource, btype = _seed(session)
    contact = Contact(name="Max")
    session.add(contact)
    session.flush()

    series, created, _skipped = series_service.create_series(
        session, _data(resource, btype, contacts=[contact.id])
    )
    assert created == 3
    for occ in series_service.list_occurrences(session, series.id):
        assert [c.id for c in occ.contacts] == [contact.id]


def test_create_series_with_booker_links_live(session):
    resource, btype = _seed(session)
    booker = Booker(name="1. Mannschaft", size=25)
    contact = Contact(name="Max")
    booker.contacts = [contact]
    session.add_all([booker, contact])
    session.flush()

    series, created, _skipped = series_service.create_series(
        session, _data(resource, btype, booker_id=booker.id, contacts=[contact.id])
    )
    assert created == 3
    for occ in series_service.list_occurrences(session, series.id):
        assert occ.booker_id == booker.id
        assert occ.title is None
        assert occ.size is None
        assert occ.contacts == []
