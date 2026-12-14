import datetime
from types import SimpleNamespace

from service import areas, conflict

D = datetime.date(2026, 12, 14)


def mk(resource_id=1, d=D, start=datetime.time(18, 0), end=datetime.time(20, 0), mask=15):
    return SimpleNamespace(
        resource_id=resource_id, date=d, start_time=start, end_time=end, areas_mask=mask
    )


def test_same_everything_conflicts():
    assert conflict.bookings_conflict(mk(), mk())


def test_different_resource_no_conflict():
    assert not conflict.bookings_conflict(mk(resource_id=1), mk(resource_id=2))


def test_different_date_no_conflict():
    assert not conflict.bookings_conflict(mk(d=D), mk(d=datetime.date(2026, 12, 15)))


def test_disjoint_areas_no_conflict():
    assert not conflict.bookings_conflict(mk(mask=areas.HALF_1), mk(mask=areas.HALF_2))


def test_partial_area_overlap_conflicts():
    assert conflict.bookings_conflict(
        mk(mask=areas.HALF_1), mk(mask=areas.combine(areas.HALF_1, areas.Q3))
    )


def test_time_overlap_matrix():
    a = mk(start=datetime.time(18, 0), end=datetime.time(20, 0))
    cases = [
        (datetime.time(17, 0), datetime.time(18, 0), False),  # touches start
        (datetime.time(17, 0), datetime.time(18, 30), True),  # overlaps start
        (datetime.time(18, 0), datetime.time(20, 0), True),  # identical
        (datetime.time(19, 0), datetime.time(21, 0), True),  # overlaps end
        (datetime.time(20, 0), datetime.time(21, 0), False),  # touches end
        (datetime.time(17, 0), datetime.time(21, 0), True),  # surrounds
        (datetime.time(18, 30), datetime.time(19, 30), True),  # inside
        (datetime.time(20, 30), datetime.time(21, 0), False),  # after
        (datetime.time(16, 0), datetime.time(17, 0), False),  # before
    ]
    for start, end, expected in cases:
        assert conflict.bookings_conflict(a, mk(start=start, end=end)) == expected


def test_area_and_time_must_both_overlap():
    # overlapping time but disjoint area → no conflict
    assert not conflict.bookings_conflict(mk(mask=areas.HALF_1), mk(mask=areas.HALF_2))
    # overlapping area but disjoint time → no conflict
    assert not conflict.bookings_conflict(
        mk(start=datetime.time(18, 0), end=datetime.time(19, 0)),
        mk(start=datetime.time(19, 0), end=datetime.time(20, 0)),
    )


def test_area_overlap_exhaustive_with_time_overlap():
    # For every mask pair, conflict on area iff masks share a bit (given time overlap).
    for mask_a in range(16):
        for mask_b in range(16):
            a = mk(mask=mask_a)
            b = mk(mask=mask_b)
            assert conflict.bookings_conflict(a, b) == areas.overlaps(mask_a, mask_b)
