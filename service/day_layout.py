"""Layout helpers for the day grid — pure functions.

The day view is a scheduler grid: the vertical axis is time, the horizontal
axis is the resource, further split into area lanes (quarters → 4, halves → 2,
none → 1). A booking block spans its time range vertically and its area lanes
horizontally.
"""

from service import areas


def _to_seconds(t) -> int:
    return t.hour * 3600 + t.minute * 60 + t.second


def build_blocks(bookings, day_start, day_end, divisions="quarters") -> list[dict]:
    """Position bookings in a resource lane as percentage-based blocks.

    Returns dicts with top_pct/height_pct (time) and left_pct/width_pct (area
    lanes within the resource, scaled to its division mode).
    """
    start_s = _to_seconds(day_start)
    total = _to_seconds(day_end) - start_s
    if total <= 0:
        total = 1

    lane_count = areas.lane_count(divisions)

    blocks = []
    for booking in bookings:
        top = max(0.0, (_to_seconds(booking.start_time) - start_s) / total)
        bottom = min(1.0, (_to_seconds(booking.end_time) - start_s) / total)
        for start, count in areas.lane_runs(booking.areas_mask, divisions):
            blocks.append(
                {
                    "booking": booking,
                    "top_pct": top * 100,
                    "height_pct": max((bottom - top) * 100, 1.0),
                    "left_pct": start / lane_count * 100,
                    "width_pct": count / lane_count * 100,
                }
            )
    return blocks
