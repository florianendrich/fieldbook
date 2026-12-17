"""Recurring booking series: materialization and preview."""

from datetime import timedelta
from types import SimpleNamespace

from sqlalchemy import select

from database.models.booking import Booking
from database.models.booking_series import BookingSeries
from database.models.booking_type import BookingType
from database.models.holiday import Holiday
from database.models.resource import Resource
from service import areas, booking_service, contact_service
from service.errors import NotFoundError, ValidationError


def list_series(session):
    return session.scalars(
        select(BookingSeries).order_by(BookingSeries.start_date)
    ).all()


def get_series(session, series_id):
    series = session.get(BookingSeries, series_id)
    if series is None:
        raise NotFoundError("Serie nicht gefunden.")
    return series


def list_occurrences(session, series_id):
    return session.scalars(
        select(Booking).where(Booking.series_id == series_id).order_by(Booking.date)
    ).all()


def occurrence_dates(start_date, end_date, weekday, interval):
    """Dates matching weekday, stepping `interval` weeks, within [start_date, end_date]."""
    current = start_date
    while current.weekday() != weekday:
        current += timedelta(days=1)
    step = timedelta(weeks=max(1, interval))
    dates = []
    while current <= end_date:
        dates.append(current)
        current += step
    return dates


def preview_series(session, data):
    """Occurrences with skip/conflict flags, without writing anything."""
    dates = occurrence_dates(
        data["start_date"], data["end_date"], data["weekday"], data.get("interval") or 1
    )
    public = {
        h.date
        for h in session.scalars(select(Holiday).where(Holiday.kind == "public")).all()
    }
    school = {
        h.date
        for h in session.scalars(select(Holiday).where(Holiday.kind == "school")).all()
    }
    skip_holidays = bool(data.get("skip_holidays", True))
    candidate = _candidate(data)

    result = []
    for day in dates:
        candidate.date = day
        conflicts = booking_service.find_conflicts(session, candidate)
        result.append(
            {
                "date": day,
                "is_holiday": day in public,
                "is_school_holiday": day in school,
                "skip_holiday": skip_holidays and day in public,
                "conflicts": conflicts,
            }
        )
    return result


def create_series(session, data):
    """Create the series and materialize non-skipped, non-conflicting occurrences."""
    series = BookingSeries()
    _apply(session, series, data)
    session.add(series)
    session.flush()

    public = {
        h.date
        for h in session.scalars(select(Holiday).where(Holiday.kind == "public")).all()
    }
    dates = occurrence_dates(series.start_date, series.end_date, series.weekday, series.interval)

    created = 0
    skipped = []
    for day in dates:
        if series.skip_holidays and day in public:
            skipped.append((day, "holiday"))
            continue
        booking = _booking_from_series(series, day)
        if booking_service.find_conflicts(session, booking):
            skipped.append((day, "conflict"))
            continue
        session.add(booking)
        created += 1

    session.commit()
    return series, created, skipped


def delete_series(session, series_id):
    series = get_series(session, series_id)
    for booking in session.scalars(select(Booking).where(Booking.series_id == series.id)).all():
        session.delete(booking)
    session.delete(series)
    session.commit()


def _candidate(data):
    return SimpleNamespace(
        resource_id=data["resource_id"],
        date=None,
        start_time=data["start_time"],
        end_time=data["end_time"],
        areas_mask=data["areas_mask"],
    )


def _booking_from_series(series, day):
    booking = Booking(
        resource_id=series.resource_id,
        areas_mask=series.areas_mask,
        date=day,
        start_time=series.start_time,
        end_time=series.end_time,
        type_id=series.type_id,
        booker_id=series.booker_id,
        internal_note=series.internal_note,
        public_note=series.public_note,
        show_public=series.show_public,
        series_id=series.id,
        recurrence_status="active",
    )
    if series.booker_id is not None:
        # Linked to a booker: title/size/contacts are read live from the booker.
        booking.title = None
        booking.size = None
    else:
        booking.title = series.title
        booking.size = series.size
        booking.contacts = list(series.contacts)
    return booking


def _apply(session, series, data):
    series.resource_id = int(data.get("resource_id") or 0)
    series.type_id = int(data.get("type_id") or 0)
    series.areas_mask = int(data.get("areas_mask") or 0)
    series.weekday = int(data.get("weekday") or 0)
    series.start_date = data.get("start_date")
    series.end_date = data.get("end_date")
    series.start_time = data.get("start_time")
    series.end_time = data.get("end_time")
    series.interval = int(data.get("interval") or 1)
    series.booker_id = int(data["booker_id"]) if data.get("booker_id") else None
    if series.booker_id is not None:
        series.title = None
        series.size = None
        series.contacts = []
    else:
        series.title = (data.get("title") or "").strip() or None
        series.size = int(data["size"]) if data.get("size") else None
        series.contacts = contact_service.contacts_by_ids(session, data.get("contacts") or [])
    series.internal_note = data.get("internal_note") or None
    series.public_note = data.get("public_note") or None
    series.show_public = bool(data.get("show_public", True))
    series.skip_holidays = bool(data.get("skip_holidays", True))
    _validate(session, series)


def _validate(session, series):
    resource = session.get(Resource, series.resource_id)
    if resource is None:
        raise ValidationError({"resource_id": "Ressource nicht gefunden."})
    if not areas.is_valid_mask_for(series.areas_mask, resource.divisions):
        raise ValidationError({"areas_mask": "Ungültiger Bereich für diese Ressource."})
    if series.start_date is None or series.end_date is None or series.start_date > series.end_date:
        raise ValidationError({"end_date": "Zeitraum ungültig."})
    if series.start_time is None or series.end_time is None or series.start_time >= series.end_time:
        raise ValidationError({"end_time": "Zeiten ungültig."})
    if not 0 <= series.weekday <= 6:
        raise ValidationError({"weekday": "Wochentag ungültig."})
    if not 1 <= (series.interval or 0) <= 4:
        raise ValidationError({"interval": "Intervall muss 1-4 sein."})
    if session.get(BookingType, series.type_id) is None:
        raise ValidationError({"type_id": "Buchungsart nicht gefunden."})
