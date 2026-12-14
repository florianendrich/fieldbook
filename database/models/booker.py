from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .booker_contact import booker_contacts

if TYPE_CHECKING:
    from .contact import Contact


class Booker(Base):
    """The entity that books: internal squad, external club, or other."""

    __tablename__ = "bookers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    kind: Mapped[str] = mapped_column(String, default="team")  # team | club | other
    size: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

    contacts: Mapped[list["Contact"]] = relationship(
        secondary=booker_contacts, back_populates="bookers"
    )
