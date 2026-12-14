from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class BookingType(Base):
    """Admin-editable booking category; `is_block` marks a closure type (e.g. Sperrung)."""

    __tablename__ = "booking_types"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True)
    color: Mapped[str | None] = mapped_column(String)
    is_block: Mapped[bool] = mapped_column(Boolean, default=False)
