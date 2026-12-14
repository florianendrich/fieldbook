"""Booking business logic — conflict enforcement against the database."""

from sqlalchemy import select

from database.models.booking import Booking
from service import conflict
from service.errors import ConflictError


def find_conflicts(session, candidate, exclude_id=None) -> list[Booking]:
    """Return existing bookings that conflict with `candidate`.

    `candidate` exposes resource_id, date, start_time, end_time, areas_mask.
    `exclude_id` ignores a specific booking id (used when editing an existing row).
    """
    stmt = select(Booking).where(
        Booking.resource_id == candidate.resource_id,
        Booking.date == candidate.date,
    )
    if exclude_id is not None:
        stmt = stmt.where(Booking.id != exclude_id)

    return [
        booking
        for booking in session.scalars(stmt).all()
        if conflict.bookings_conflict(booking, candidate)
    ]


def ensure_no_conflict(session, candidate, exclude_id=None) -> None:
    """Raise ConflictError if `candidate` overlaps an existing booking."""
    conflicts = find_conflicts(session, candidate, exclude_id=exclude_id)
    if conflicts:
        raise ConflictError(conflicts=conflicts)
