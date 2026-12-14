import datetime

from sqlalchemy import Date, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class Holiday(Base):
    """Cached holiday (public or school) from the OpenHolidays API."""

    __tablename__ = "holidays"
    __table_args__ = (
        UniqueConstraint("date", "kind", "region", name="uq_holiday_date_kind_region"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[datetime.date] = mapped_column(Date)
    name: Mapped[str] = mapped_column(String)
    kind: Mapped[str] = mapped_column(String)  # public | school
    region: Mapped[str] = mapped_column(String)
