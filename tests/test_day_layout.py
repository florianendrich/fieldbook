import datetime
from types import SimpleNamespace

from service import day_layout

START = datetime.time(8, 0)
END = datetime.time(20, 0)


def _b(start, end, mask):
    return SimpleNamespace(start_time=start, end_time=end, areas_mask=mask)


def test_single_whole_field_block_quarters():
    # Whole field (mask 15) on a quarters resource: 4 lanes, full width.
    blocks = day_layout.build_blocks(
        [_b(datetime.time(14, 0), datetime.time(16, 0), 15)], START, END, "quarters"
    )
    assert len(blocks) == 1
    b = blocks[0]
    assert b["left_pct"] == 0
    assert b["width_pct"] == 100
    assert abs(b["top_pct"] - 50) < 0.01  # 14:00 is halfway of 08:00-20:00
    assert abs(b["height_pct"] - (2 / 12 * 100)) < 0.01


def test_halves_stack_side_by_side():
    blocks = day_layout.build_blocks(
        [
            _b(datetime.time(18, 0), datetime.time(19, 0), 3),  # Hälfte 1
            _b(datetime.time(18, 0), datetime.time(19, 0), 12),  # Hälfte 2
        ],
        START,
        END,
        "halves",
    )
    assert sorted(b["left_pct"] for b in blocks) == [0, 50]
    for b in blocks:
        assert b["width_pct"] == 50
        assert abs(b["height_pct"] - (1 / 12 * 100)) < 0.01


def test_none_division_is_single_full_width_lane():
    blocks = day_layout.build_blocks(
        [_b(datetime.time(10, 0), datetime.time(11, 0), 15)], START, END, "none"
    )
    assert len(blocks) == 1
    assert blocks[0]["left_pct"] == 0
    assert blocks[0]["width_pct"] == 100


def test_non_contiguous_mask_yields_two_blocks():
    blocks = day_layout.build_blocks(
        [_b(datetime.time(10, 0), datetime.time(11, 0), 5)], START, END, "quarters"
    )
    assert len(blocks) == 2  # Q1 and Q3 as separate runs
    assert sorted(b["left_pct"] for b in blocks) == [0, 50]
    for b in blocks:
        assert b["width_pct"] == 25


def test_whole_field_on_halves_spans_both_lanes():
    blocks = day_layout.build_blocks(
        [_b(datetime.time(10, 0), datetime.time(11, 0), 15)], START, END, "halves"
    )
    assert len(blocks) == 1
    assert blocks[0]["left_pct"] == 0
    assert blocks[0]["width_pct"] == 100
