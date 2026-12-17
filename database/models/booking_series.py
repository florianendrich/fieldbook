import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, ForeignKey, Integer, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .booking_series_contact import booking_series_contacts

if TYPE_CHECKING:
    from .booker import Booker
    from .booking import Booking
    from .booking_type import BookingType
    from .contact import Contact
    from .resource import Resource


class BookingSeries(Base):
    """Recurrence template; occurrences are materialized as Booking rows."""

    __tablename__ = "booking_series"

    id: Mapped[int] = mapped_column(primary_key=True)
    resource_id: Mapped[int] = mapped_column(ForeignKey("resources.id"))
    areas_mask: Mapped[int] = mapped_column(Integer)
    type_id: Mapped[int] = mapped_column(ForeignKey("booking_types.id"))
    weekday: Mapped[int] = mapped_column(Integer)  # 0=Monday .. 6=Sunday
    start_date: Mapped[datetime.date] = mapped_column(Date)
    end_date: Mapped[datetime.date] = mapped_column(Date)
    start_time: Mapped[datetime.time] = mapped_column(Time)
    end_time: Mapped[datetime.time] = mapped_column(Time)
    interval: Mapped[int] = mapped_column(Integer, default=1)  # 1=weekly, 2=bi-weekly, ...
    title: Mapped[str | None] = mapped_column(String)
    booker_id: Mapped[int | None] = mapped_column(ForeignKey("bookers.id"))
    size: Mapped[int | None] = mapped_column(Integer)
    internal_note: Mapped[str | None] = mapped_column(Text)
    public_note: Mapped[str | None] = mapped_column(Text)
    show_public: Mapped[bool] = mapped_column(Boolean, default=True)
    skip_holidays: Mapped[bool] = mapped_column(Boolean, default=True)

    resource: Mapped["Resource"] = relationship()
    type: Mapped["BookingType"] = relationship()
    booker: Mapped["Booker"] = relationship()
    contacts: Mapped[list["Contact"]] = relationship(secondary=booking_series_contacts)
    bookings: Mapped[list["Booking"]] = relationship(back_populates="series")
