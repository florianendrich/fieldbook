"""Holiday cache: fetch public + school holidays from OpenHolidays API, store per day."""

import json
import urllib.request
from datetime import date, timedelta

from sqlalchemy import select

from database.models.holiday import Holiday
from service import clock
from service.errors import ServiceError


def fetch_and_cache(session, region="DE-BY", year=None):
    """Fetch public + school holidays for a region/year and cache them per day."""
    if year is None:
        year = clock.today().year
    country = region.split("-")[0]
    valid_from = f"{year}-01-01"
    valid_to = f"{year}-12-31"

    total = 0
    for kind, endpoint in (("public", "PublicHolidays"), ("school", "SchoolHolidays")):
        items = _fetch(endpoint, country, region, valid_from, valid_to)
        for day, name in _expand(items):
            _upsert(session, day, name, kind, region)
            total += 1
    session.commit()
    return total


def list_holidays(session):
    return session.scalars(select(Holiday).order_by(Holiday.date, Holiday.kind)).all()


def is_holiday(session, day, region=None):
    stmt = select(Holiday).where(Holiday.date == day)
    if region:
        stmt = stmt.where(Holiday.region == region)
    return session.scalars(stmt).first() is not None


def _fetch(endpoint, country, region, valid_from, valid_to):
    url = (
        f"https://openholidaysapi.org/{endpoint}"
        f"?countryIsoCode={country}&subdivisionCode={region}"
        f"&validFrom={valid_from}&validTo={valid_to}&languageIsoCode=DE"
    )
    try:
        with urllib.request.urlopen(url, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:  # noqa: BLE001 - report a single user-facing error
        raise ServiceError(f"Feiertage konnten nicht abgerufen werden: {e}") from e


def _expand(items):
    """Yield (date, name) for every day covered by each holiday item."""
    result = []
    for item in items:
        start = date.fromisoformat(item["startDate"])
        end = date.fromisoformat(item["endDate"])
        name = item["name"][0]["text"] if item.get("name") else item.get("id", "")
        day = start
        while day <= end:
            result.append((day, name))
            day += timedelta(days=1)
    return result


def _upsert(session, day, name, kind, region):
    existing = session.scalars(
        select(Holiday).where(
            Holiday.date == day, Holiday.kind == kind, Holiday.region == region
        )
    ).first()
    if existing is None:
        session.add(Holiday(date=day, name=name, kind=kind, region=region))
