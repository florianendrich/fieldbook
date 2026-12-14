"""Pure conflict detection for bookings — no DB, no side effects.

Times are naive wall-clock (Europe/Berlin): we only compare local clock order,
never compute durations, so DST is handled naturally. Bookings never cross midnight.
"""


def times_overlap(start_a, end_a, start_b, end_b) -> bool:
    """Half-open interval overlap: [start_a, end_a) vs [start_b, end_b)."""
    return start_a < end_b and start_b < end_a


def bookings_conflict(a, b) -> bool:
    """Conflict iff same resource, same date, overlapping time and overlapping areas.

    `a` and `b` are any objects exposing `resource_id`, `date`, `start_time`,
    `end_time` and `areas_mask` (e.g. Booking model instances).
    """
    if a.resource_id != b.resource_id:
        return False
    if a.date != b.date:
        return False
    if (a.areas_mask & b.areas_mask) == 0:
        return False
    return times_overlap(a.start_time, a.end_time, b.start_time, b.end_time)
