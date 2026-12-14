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
