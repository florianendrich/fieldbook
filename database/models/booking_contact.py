from sqlalchemy import Column, ForeignKey, Table

from .base import Base

# Many-to-many: a booking has multiple contacts; a contact can belong to many bookings.
booking_contacts = Table(
    "booking_contacts",
    Base.metadata,
    Column("booking_id", ForeignKey("bookings.id"), primary_key=True),
    Column("contact_id", ForeignKey("contacts.id"), primary_key=True),
)
