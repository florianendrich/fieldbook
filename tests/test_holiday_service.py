import datetime

from database.models.holiday import Holiday
from service import holiday_service


def test_expand_single_day():
    items = [
        {"startDate": "2026-01-01", "endDate": "2026-01-01", "name": [{"text": "Neujahr"}]}
    ]
    assert holiday_service._expand(items) == [(datetime.date(2026, 1, 1), "Neujahr")]


def test_expand_range():
    items = [
        {
            "startDate": "2026-02-23",
            "endDate": "2026-02-25",
            "name": [{"text": "Winterferien"}],
        }
    ]
    result = holiday_service._expand(items)
    assert [r[0] for r in result] == [
        datetime.date(2026, 2, 23),
        datetime.date(2026, 2, 24),
        datetime.date(2026, 2, 25),
    ]
    assert result[0][1] == "Winterferien"


def test_is_holiday_and_list(session):
    session.add(
        Holiday(date=datetime.date(2026, 1, 1), name="Neujahr", kind="public", region="DE-BY")
    )
    session.flush()

    assert holiday_service.is_holiday(session, datetime.date(2026, 1, 1))
    assert not holiday_service.is_holiday(session, datetime.date(2026, 1, 2))
    assert len(holiday_service.list_holidays(session)) == 1
