from sqlalchemy import Column, ForeignKey, Table

from .base import Base

# Many-to-many: a booker has multiple contacts; a contact can belong to many bookers.
booker_contacts = Table(
    "booker_contacts",
    Base.metadata,
    Column("booker_id", ForeignKey("bookers.id"), primary_key=True),
    Column("contact_id", ForeignKey("contacts.id"), primary_key=True),
)
