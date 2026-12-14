from babel.dates import format_date as babel_format_date
from flask_babel import get_locale

from service import areas
from webserver import app

WEEKDAY_NAMES = [
    "Montag",
    "Dienstag",
    "Mittwoch",
    "Donnerstag",
    "Freitag",
    "Samstag",
    "Sonntag",
]


@app.template_filter("area_label")
def area_label(mask):
    return areas.label(mask)


@app.template_filter("weekday_name")
def weekday_name(weekday):
    return WEEKDAY_NAMES[weekday] if 0 <= weekday <= 6 else str(weekday)


@app.template_filter("interval_label")
def interval_label(interval):
    if interval == 1:
        return "wöchentlich"
    return f"alle {interval} Wochen"


@app.template_filter("format_date")
def format_date(value, fmt="full"):
    return babel_format_date(value, format=fmt, locale=get_locale() or "de")
