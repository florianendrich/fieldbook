"""Layout helpers for the day grid — pure functions.

A resource lane is a rectangle: the horizontal axis is time, the vertical axis is
the four quarters (Q1 at top, Q4 at bottom). A booking block spans its time range
and its contiguous area runs.
"""

from service import areas


def _to_seconds(t) -> int:
    return t.hour * 3600 + t.minute * 60 + t.second


def build_blocks(bookings, day_start, day_end) -> list[dict]:
    """Position bookings in a lane as percentage-based blocks.

    Returns dicts with left_pct/width_pct (time) and top_pct/height_pct (area).
    """
    start_s = _to_seconds(day_start)
    total = _to_seconds(day_end) - start_s
    if total <= 0:
        total = 1

    blocks = []
    for booking in bookings:
        left = max(0.0, (_to_seconds(booking.start_time) - start_s) / total)
        right = min(1.0, (_to_seconds(booking.end_time) - start_s) / total)
        for start, count in areas.runs(booking.areas_mask):
            blocks.append(
                {
                    "booking": booking,
                    "left_pct": left * 100,
                    "width_pct": max((right - left) * 100, 1.0),
                    "top_pct": start / 4 * 100,
                    "height_pct": count / 4 * 100,
                }
            )
    return blocks
