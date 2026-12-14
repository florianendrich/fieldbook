from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class Setting(Base):
    """Singleton settings row (id=1)."""

    __tablename__ = "settings"

    id: Mapped[int] = mapped_column(primary_key=True)
    grid_minutes: Mapped[int] = mapped_column(Integer, default=15)
    region: Mapped[str] = mapped_column(String, default="DE-BY")
    club_name: Mapped[str] = mapped_column(String, default="")
    color_primary: Mapped[str] = mapped_column(String, default="#15803d")
    color_secondary: Mapped[str] = mapped_column(String, default="#22c55e")
    public_show_booker: Mapped[bool] = mapped_column(Boolean, default=True)
    public_show_contact_name: Mapped[bool] = mapped_column(Boolean, default=True)
    public_show_contact_phone: Mapped[bool] = mapped_column(Boolean, default=False)
    public_show_contact_email: Mapped[bool] = mapped_column(Boolean, default=False)
    public_show_size: Mapped[bool] = mapped_column(Boolean, default=False)
