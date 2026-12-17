"""Booking business logic — CRUD with conflict enforcement."""

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from database.models.booking import Booking
from database.models.booking_type import BookingType
from database.models.resource import Resource
from service import areas, conflict, contact_service
from service.errors import ConflictError, NotFoundError, ValidationError


def list_bookings_for_date(session, day):
    bookings = session.scalars(
        select(Booking)
        .options(
            selectinload(Booking.type),
            selectinload(Booking.booker),
            selectinload(Booking.resource),
            selectinload(Booking.contacts),
        )
        .where(Booking.date == day)
        .order_by(Booking.start_time)
    ).all()
    return [b for b in bookings if b.recurrence_status != "cancelled"]


def list_bookings_between(session, start, end):
    bookings = session.scalars(
        select(Booking)
        .options(
            selectinload(Booking.type),
            selectinload(Booking.booker),
            selectinload(Booking.resource),
            selectinload(Booking.contacts),
        )
        .where(Booking.date >= start, Booking.date <= end)
        .order_by(Booking.date, Booking.start_time)
    ).all()
    return [b for b in bookings if b.recurrence_status != "cancelled"]


def get_booking(session, booking_id):
    booking = session.get(Booking, booking_id)
    if booking is None:
        raise NotFoundError("Buchung nicht gefunden.")
    return booking


def create_booking(session, data):
    booking = Booking()
    _apply(session, booking, data)
    ensure_no_conflict(session, booking)
    session.add(booking)
    session.commit()
    return booking


def update_booking(session, booking_id, data):
    booking = get_booking(session, booking_id)
    _apply(session, booking, data)
    if booking.series_id is not None:
        booking.recurrence_status = "edited"
    ensure_no_conflict(session, booking, exclude_id=booking.id)
    session.commit()
    return booking


def cancel_booking(session, booking_id):
    """Skip/cancel a single occurrence: frees its area, keeps it linked to the series."""
    booking = get_booking(session, booking_id)
    booking.recurrence_status = "cancelled"
    session.commit()
    return booking


def reactivate_booking(session, booking_id):
    booking = get_booking(session, booking_id)
    booking.recurrence_status = "active"
    ensure_no_conflict(session, booking, exclude_id=booking.id)
    session.commit()
    return booking


def delete_booking(session, booking_id):
    booking = get_booking(session, booking_id)
    session.delete(booking)
    session.commit()


def find_conflicts(session, candidate, exclude_id=None) -> list[Booking]:
    """Return existing (non-cancelled) bookings that conflict with `candidate`."""
    stmt = select(Booking).where(
        Booking.resource_id == candidate.resource_id,
        Booking.date == candidate.date,
    )
    if exclude_id is not None:
        stmt = stmt.where(Booking.id != exclude_id)

    return [
        booking
        for booking in session.scalars(stmt).all()
        if booking.recurrence_status != "cancelled"
        and conflict.bookings_conflict(booking, candidate)
    ]


def ensure_no_conflict(session, candidate, exclude_id=None) -> None:
    """Raise ConflictError if `candidate` overlaps an existing booking."""
    conflicts = find_conflicts(session, candidate, exclude_id=exclude_id)
    if conflicts:
        raise ConflictError(conflicts=conflicts)


def _apply(session, booking, data):
    booking.resource_id = int(data.get("resource_id") or 0)
    booking.type_id = int(data.get("type_id") or 0)
    booking.areas_mask = int(data.get("areas_mask") or 0)
    booking.date = data.get("date")
    booking.start_time = data.get("start_time")
    booking.end_time = data.get("end_time")
    booking.booker_id = int(data["booker_id"]) if data.get("booker_id") else None
    if booking.booker_id is not None:
        # Linked to a booker: title/size/contacts are read live from the booker.
        booking.title = None
        booking.size = None
        booking.contacts = []
    else:
        booking.title = (data.get("title") or "").strip() or None
        booking.size = int(data["size"]) if data.get("size") else None
        booking.contacts = contact_service.contacts_by_ids(session, data.get("contacts") or [])
    booking.internal_note = data.get("internal_note") or None
    booking.public_note = data.get("public_note") or None
    booking.show_public = bool(data.get("show_public", True))
    _validate(session, booking)


def _validate(session, booking):
    resource = session.get(Resource, booking.resource_id)
    if resource is None:
        raise ValidationError({"resource_id": "Ressource nicht gefunden."})
    if not areas.is_valid_mask_for(booking.areas_mask, resource.divisions):
        raise ValidationError({"areas_mask": "Ungültiger Bereich für diese Ressource."})
    if booking.date is None:
        raise ValidationError({"date": "Datum ist erforderlich."})
    if booking.start_time is None or booking.end_time is None:
        raise ValidationError({"end_time": "Zeiten sind erforderlich."})
    if booking.start_time >= booking.end_time:
        raise ValidationError({"end_time": "Endzeit muss nach der Startzeit liegen."})
    if session.get(BookingType, booking.type_id) is None:
        raise ValidationError({"type_id": "Buchungsart nicht gefunden."})
