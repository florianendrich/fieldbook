from service import areas


def test_quarter_constants_are_distinct_bits():
    assert areas.Q1 == 1
    assert areas.Q2 == 2
    assert areas.Q3 == 4
    assert areas.Q4 == 8


def test_whole_and_halves():
    assert areas.WHOLE == 15
    assert areas.HALF_1 == 3
    assert areas.HALF_2 == 12


def test_combine_builds_expected_masks():
    assert areas.combine(areas.Q1, areas.Q2) == areas.HALF_1
    assert areas.combine(areas.Q3, areas.Q4) == areas.HALF_2
    assert areas.combine(areas.Q1, areas.Q2, areas.Q3, areas.Q4) == areas.WHOLE
    assert areas.combine(areas.HALF_2, areas.Q1) == 13  # Half 2 + Q1
    assert areas.combine() == 0


def test_overlaps_exhaustive_pairs():
    for mask_a in range(16):
        for mask_b in range(16):
            assert areas.overlaps(mask_a, mask_b) == ((mask_a & mask_b) != 0)


def test_overlaps_is_symmetric():
    for mask_a in range(16):
        for mask_b in range(16):
            assert areas.overlaps(mask_a, mask_b) == areas.overlaps(mask_b, mask_a)


def test_quarters():
    assert areas.quarters(areas.WHOLE) == [1, 2, 4, 8]
    assert areas.quarters(areas.HALF_1) == [1, 2]
    assert areas.quarters(areas.HALF_2) == [4, 8]
    assert areas.quarters(13) == [1, 4, 8]
    assert areas.quarters(0) == []


def test_is_valid_mask():
    assert not areas.is_valid_mask(0)
    assert not areas.is_valid_mask(16)
    assert not areas.is_valid_mask(-1)
    for mask in range(1, 16):
        assert areas.is_valid_mask(mask)


def test_runs():
    assert areas.runs(areas.WHOLE) == [(0, 4)]
    assert areas.runs(areas.HALF_1) == [(0, 2)]
    assert areas.runs(areas.HALF_2) == [(2, 2)]
    assert areas.runs(1) == [(0, 1)]
    assert areas.runs(13) == [(0, 1), (2, 2)]  # Q1 + Q3+Q4
    assert areas.runs(5) == [(0, 1), (2, 1)]  # Q1 + Q3


def test_label():
    assert areas.label(areas.WHOLE) == "Ganzes Feld"
    assert areas.label(areas.HALF_1) == "Hälfte 1"
    assert areas.label(areas.HALF_2) == "Hälfte 2"
    assert areas.label(13) == "Q1 + Q3 + Q4"
    assert areas.label(0) == "-"


def test_valid_masks_for_divisions():
    assert areas.valid_masks_for("quarters") == tuple(range(1, 16))
    assert areas.valid_masks_for("halves") == (3, 12, 15)
    assert areas.valid_masks_for("none") == (15,)


def test_is_valid_mask_for():
    # quarters: any 1..15
    assert areas.is_valid_mask_for(1, "quarters")
    assert areas.is_valid_mask_for(15, "quarters")
    assert not areas.is_valid_mask_for(0, "quarters")
    assert not areas.is_valid_mask_for(16, "quarters")
    # halves: only 3, 12, 15
    assert areas.is_valid_mask_for(3, "halves")
    assert areas.is_valid_mask_for(12, "halves")
    assert areas.is_valid_mask_for(15, "halves")
    assert not areas.is_valid_mask_for(1, "halves")
    assert not areas.is_valid_mask_for(7, "halves")
    # none: only whole
    assert areas.is_valid_mask_for(15, "none")
    assert not areas.is_valid_mask_for(3, "none")


def test_option_by_mask():
    # quarters: whole field is the four quarters
    assert areas.option_by_mask("quarters", 15) == [1, 2, 4, 8]
    assert areas.option_by_mask("quarters", 3) == [1, 2]
    assert areas.option_by_mask("quarters", 13) == [1, 4, 8]
    # halves: whole is both halves
    assert areas.option_by_mask("halves", 15) == [3, 12]
    assert areas.option_by_mask("halves", 3) == [3]
    assert areas.option_by_mask("halves", 12) == [12]
    assert areas.option_by_mask("halves", 1) == []
    # none
    assert areas.option_by_mask("none", 15) == [15]
    assert areas.option_by_mask("none", 3) == []


def test_lane_count_and_labels():
    assert areas.lane_count("quarters") == 4
    assert areas.lane_count("halves") == 2
    assert areas.lane_count("none") == 1
    assert areas.lane_labels("quarters") == ["Q1", "Q2", "Q3", "Q4"]
    assert areas.lane_labels("halves") == ["Hälfte 1", "Hälfte 2"]
    assert areas.lane_labels("none") == ["Ganzes Feld"]


def test_lane_runs():
    assert areas.lane_runs(15, "quarters") == [(0, 4)]
    assert areas.lane_runs(3, "quarters") == [(0, 2)]
    assert areas.lane_runs(12, "quarters") == [(2, 2)]
    # halves: quarters 0-1 → lane 0, quarters 2-3 → lane 1
    assert areas.lane_runs(3, "halves") == [(0, 1)]
    assert areas.lane_runs(12, "halves") == [(1, 1)]
    assert areas.lane_runs(15, "halves") == [(0, 2)]
    # none: everything in one lane
    assert areas.lane_runs(15, "none") == [(0, 1)]
