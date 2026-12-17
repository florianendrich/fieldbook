from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class Resource(Base):
    """A bookable thing: a field, later a hall or changing rooms."""

    __tablename__ = "resources"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    kind: Mapped[str] = mapped_column(String, default="field")  # field | hall
    size: Mapped[str | None] = mapped_column(String)  # e.g. "105 x 68 m"
    divisions: Mapped[str] = mapped_column(String, default="quarters")  # quarters | halves | none
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
