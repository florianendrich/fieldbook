"""Timezone-aware 'now' helpers (app runs on Europe/Berlin wall-clock)."""

from datetime import datetime
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")


def today():
    """Today's date in Europe/Berlin."""
    return datetime.now(BERLIN).date()
