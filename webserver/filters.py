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

MONTH_NAMES = [
    "Januar",
    "Februar",
    "März",
    "April",
    "Mai",
    "Juni",
    "Juli",
    "August",
    "September",
    "Oktober",
    "November",
    "Dezember",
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


@app.template_filter("day_name")
def day_name(value):
    return WEEKDAY_NAMES[value.weekday()]


@app.template_filter("month_name")
def month_name(value):
    return MONTH_NAMES[value.month - 1]
