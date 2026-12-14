"""Public-facing projections. These never include internal fields (internal_note,
contact phone/email, or size unless configured), so the public layer cannot leak them."""

from types import SimpleNamespace


def to_public(booking, settings):
    return SimpleNamespace(
        id=booking.id,
        resource_id=booking.resource_id,
        type_id=booking.type_id,
        booker_id=booking.booker_id,
        date=booking.date,
        start_time=booking.start_time,
        end_time=booking.end_time,
        areas_mask=booking.areas_mask,
        type_name=booking.type.name if booking.type else None,
        type_color=booking.type.color if booking.type else None,
        title=booking.title,
        public_note=booking.public_note,
        resource_name=booking.resource.name if booking.resource else None,
        booker_name=booking.booker.name
        if booking.booker and settings.public_show_booker
        else None,
        size=booking.size if settings.public_show_size else None,
    )
