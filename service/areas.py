"""Area bitmask helpers — pure functions, no DB.

A field is divided into four quarters. Areas are represented as a bitmask:
    Q1 = 1, Q2 = 2, Q3 = 4, Q4 = 8
    Whole field = 15, Half 1 = 3 (Q1+Q2), Half 2 = 12 (Q3+Q4)
    Any combination = bitwise OR (e.g. Half 2 + Q1 = 13).
"""

Q1 = 1
Q2 = 2
Q3 = 4
Q4 = 8

QUARTERS = (Q1, Q2, Q3, Q4)
WHOLE = Q1 | Q2 | Q3 | Q4  # 15
HALF_1 = Q1 | Q2  # 3
HALF_2 = Q3 | Q4  # 12

DIVISIONS = ("quarters", "halves", "none")


def valid_masks_for(divisions: str) -> tuple[int, ...]:
    """The area masks a resource allows, depending on its division mode.

    quarters: any subset of Q1..Q4 (1..15).
    halves:   half 1 (3), half 2 (12), or both together (15).
    none:     whole field only (15).
    """
    if divisions == "halves":
        return (HALF_1, HALF_2, WHOLE)
    if divisions == "none":
        return (WHOLE,)
    return tuple(range(1, WHOLE + 1))


def is_valid_mask_for(mask: int, divisions: str) -> bool:
    """True if `mask` is allowed for a resource with the given divisions."""
    return mask in valid_masks_for(divisions)


def combine(*areas: int) -> int:
    """Combine area masks with bitwise OR."""
    mask = 0
    for area in areas:
        mask |= area
    return mask


def overlaps(mask_a: int, mask_b: int) -> bool:
    """True if two masks share at least one quarter."""
    return (mask_a & mask_b) != 0


def quarters(mask: int) -> list[int]:
    """The quarters present in a mask, in canonical order (Q1..Q4)."""
    return [quarter for quarter in QUARTERS if mask & quarter]


def is_valid_mask(mask: int) -> bool:
    """A valid mask selects at least one quarter and nothing outside Q1..Q4."""
    return 1 <= mask <= WHOLE


AREA_NAMES = {Q1: "Q1", Q2: "Q2", Q3: "Q3", Q4: "Q4"}


def runs(mask: int) -> list[tuple[int, int]]:
    """Contiguous runs of quarters as [(start_index, count), ...] (indices 0..3)."""
    indices = [i for i, q in enumerate(QUARTERS) if mask & q]
    result = []
    for idx in indices:
        if result and idx == result[-1][0] + result[-1][1]:
            result[-1] = (result[-1][0], result[-1][1] + 1)
        else:
            result.append((idx, 1))
    return result


def label(mask: int) -> str:
    """Human-readable German label for a mask."""
    if mask == WHOLE:
        return "Ganzes Feld"
    if mask == HALF_1:
        return "Hälfte 1"
    if mask == HALF_2:
        return "Hälfte 2"
    return " + ".join(AREA_NAMES[q] for q in QUARTERS if mask & q) or "-"


def option_by_mask(divisions: str, mask: int) -> list[int]:
    """The checkbox masks that must be checked to represent a stored `mask`."""
    if divisions == "quarters":
        return quarters(mask)
    if divisions == "halves":
        if mask == WHOLE:
            return [HALF_1, HALF_2]
        return [mask] if mask in (HALF_1, HALF_2) else []
    return [WHOLE] if mask == WHOLE else []
