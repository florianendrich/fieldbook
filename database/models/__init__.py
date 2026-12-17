"""Database models. Importing this package registers all tables on Base.metadata."""

from . import (  # noqa: F401
    base,
    booker,
    booker_contact,
    booking,
    booking_contact,
    booking_series,
    booking_series_contact,
    booking_type,
    contact,
    holiday,
    resource,
    setting,
    user,
)
