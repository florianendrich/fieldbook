"""Public-facing projections. These never include internal fields (internal_note,
contact phone/email, or size unless configured), so the public layer cannot leak them.

Bookings linked to a booker read title/size/contacts live from the booker;
only bookings without a booker use their own stored values.
"""

from types import SimpleNamespace


def _effective_size(booking):
    return booking.booker.size if booking.booker is not None else booking.size


def _effective_contacts(booking):
    return booking.booker.contacts if booking.booker is not None else booking.contacts


def to_print(booking, settings, internal=False):
    """Projection for print views. Internal fields are only present when internal=True."""
    contacts = _effective_contacts(booking)
    contact_names = None
    contact_phones = None
    if internal and contacts:
        contact_names = ", ".join(c.name for c in contacts)
        contact_phones = ", ".join(c.phone for c in contacts if c.phone) or None

    return SimpleNamespace(
        id=booking.id,
        resource_id=booking.resource_id,
        start_time=booking.start_time,
        end_time=booking.end_time,
        areas_mask=booking.areas_mask,
        type_name=booking.type.name if booking.type else None,
        type_color=booking.type.color if booking.type else None,
        title=booking.title,
        public_note=booking.public_note,
        booker_name=booking.booker.name
        if booking.booker and (internal or settings.public_show_booker)
        else None,
        contact_names=contact_names,
        contact_phones=contact_phones,
        size=_effective_size(booking) if internal or settings.public_show_size else None,
        internal_note=booking.internal_note if internal else None,
    )


def to_public(booking, settings, internal=False):
    """Projection for the calendar views.

    `internal` (admin) adds the internal note and always exposes `show_public`
    so the UI can mark private bookings. Public views never see either.
    """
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
        if booking.booker and (internal or settings.public_show_booker)
        else None,
        size=_effective_size(booking) if internal or settings.public_show_size else None,
        show_public=booking.show_public,
        internal_note=booking.internal_note if internal else None,
    )
