"""Database models. Importing this package registers all tables on Base.metadata."""

from . import (  # noqa: F401
    base,
    booker,
    booker_contact,
    booking,
    booking_series,
    booking_type,
    contact,
    holiday,
    resource,
    setting,
    user,
)
