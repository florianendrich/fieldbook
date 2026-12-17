from sqlalchemy import Column, ForeignKey, Table

from .base import Base

# Many-to-many: a booking series has multiple contacts.
booking_series_contacts = Table(
    "booking_series_contacts",
    Base.metadata,
    Column("booking_series_id", ForeignKey("booking_series.id"), primary_key=True),
    Column("contact_id", ForeignKey("contacts.id"), primary_key=True),
)
