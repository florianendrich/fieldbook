from sqlalchemy import select

from database.models.booking_type import BookingType
from service.errors import NotFoundError, ValidationError


def list_types(session):
    return session.scalars(select(BookingType).order_by(BookingType.name)).all()


def get_type(session, type_id):
    booking_type = session.get(BookingType, type_id)
    if booking_type is None:
        raise NotFoundError("Buchungsart nicht gefunden.")
    return booking_type


def create_type(session, data):
    booking_type = BookingType()
    _apply(booking_type, data)
    session.add(booking_type)
    session.commit()
    return booking_type


def update_type(session, type_id, data):
    booking_type = get_type(session, type_id)
    _apply(booking_type, data)
    session.commit()
    return booking_type


def delete_type(session, type_id):
    booking_type = get_type(session, type_id)
    session.delete(booking_type)
    session.commit()


def _apply(booking_type, data):
    booking_type.name = (data.get("name") or "").strip()
    booking_type.color = data.get("color") or None
    booking_type.is_block = bool(data.get("is_block"))
    if not booking_type.name:
        raise ValidationError({"name": "Name ist erforderlich."})
