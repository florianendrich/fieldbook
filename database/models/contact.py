from typing import TYPE_CHECKING

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .booker_contact import booker_contacts

if TYPE_CHECKING:
    from .booker import Booker


class Contact(Base):
    """A reusable contact person (name + phone + email)."""

    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    phone: Mapped[str | None] = mapped_column(String)
    email: Mapped[str | None] = mapped_column(String)
    notes: Mapped[str | None] = mapped_column(Text)

    bookers: Mapped[list["Booker"]] = relationship(
        secondary=booker_contacts, back_populates="contacts"
    )
