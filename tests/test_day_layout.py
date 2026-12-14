import datetime
from types import SimpleNamespace

from service import day_layout

START = datetime.time(8, 0)
END = datetime.time(20, 0)


def _b(start, end, mask):
    return SimpleNamespace(start_time=start, end_time=end, areas_mask=mask)


def test_single_whole_field_block():
    blocks = day_layout.build_blocks(
        [_b(datetime.time(14, 0), datetime.time(16, 0), 15)], START, END
    )
    assert len(blocks) == 1
    b = blocks[0]
    assert b["top_pct"] == 0
    assert b["height_pct"] == 100
    assert abs(b["left_pct"] - 50) < 0.01  # 14:00 is halfway of 08:00-20:00
    assert abs(b["width_pct"] - (2 / 12 * 100)) < 0.01


def test_half_fields_stack_vertically():
    blocks = day_layout.build_blocks(
        [
            _b(datetime.time(18, 0), datetime.time(19, 0), 3),  # Hälfte 1
            _b(datetime.time(18, 0), datetime.time(19, 0), 12),  # Hälfte 2
        ],
        START,
        END,
    )
    assert sorted(b["top_pct"] for b in blocks) == [0, 50]
    for b in blocks:
        assert b["height_pct"] == 50


def test_non_contiguous_mask_yields_two_blocks():
    blocks = day_layout.build_blocks(
        [_b(datetime.time(10, 0), datetime.time(11, 0), 5)], START, END
    )
    assert len(blocks) == 2  # Q1 and Q3 as separate runs
