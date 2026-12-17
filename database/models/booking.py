import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, ForeignKey, Integer, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .booking_contact import booking_contacts

if TYPE_CHECKING:
    from .booker import Booker
    from .booking_series import BookingSeries
    from .booking_type import BookingType
    from .contact import Contact
    from .resource import Resource


class Booking(Base):
    """A single booking (or one materialized occurrence of a series)."""

    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    resource_id: Mapped[int] = mapped_column(ForeignKey("resources.id"))
    areas_mask: Mapped[int] = mapped_column(Integer)  # bitmask over quarters
    date: Mapped[datetime.date] = mapped_column(Date)
    start_time: Mapped[datetime.time] = mapped_column(Time)
    end_time: Mapped[datetime.time] = mapped_column(Time)
    type_id: Mapped[int] = mapped_column(ForeignKey("booking_types.id"))
    title: Mapped[str | None] = mapped_column(String)
    booker_id: Mapped[int | None] = mapped_column(ForeignKey("bookers.id"))
    size: Mapped[int | None] = mapped_column(Integer)
    internal_note: Mapped[str | None] = mapped_column(Text)
    public_note: Mapped[str | None] = mapped_column(Text)
    show_public: Mapped[bool] = mapped_column(Boolean, default=True)
    series_id: Mapped[int | None] = mapped_column(ForeignKey("booking_series.id"))
    recurrence_status: Mapped[str | None] = mapped_column(String)  # active | edited | cancelled

    resource: Mapped["Resource"] = relationship()
    type: Mapped["BookingType"] = relationship()
    booker: Mapped["Booker"] = relationship()
    contacts: Mapped[list["Contact"]] = relationship(secondary=booking_contacts)
    series: Mapped["BookingSeries"] = relationship(back_populates="bookings")
