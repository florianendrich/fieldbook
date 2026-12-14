from datetime import date

from flask import render_template
from flask_login import login_required

from controller import booking_controller, resource_controller, settings_controller
from service import clock, public_queries
from webserver import app


def _parse(value):
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        return clock.today()


@app.route("/print/<date_str>")
def print_public(date_str):
    the_day = _parse(date_str)
    settings = settings_controller.get()
    bookings = [b for b in booking_controller.list_for_date(the_day) if b.show_public]
    items = [public_queries.to_print(b, settings, internal=False) for b in bookings]
    resources = [r for r in resource_controller.list_all() if r.active]
    return render_template(
        "print.html",
        day=the_day,
        items=items,
        resources=resources,
        settings=settings,
        internal=False,
    )


@app.route("/admin/print/<date_str>")
@login_required
def print_internal(date_str):
    the_day = _parse(date_str)
    settings = settings_controller.get()
    bookings = booking_controller.list_for_date(the_day)
    items = [public_queries.to_print(b, settings, internal=True) for b in bookings]
    resources = [r for r in resource_controller.list_all() if r.active]
    return render_template(
        "print.html",
        day=the_day,
        items=items,
        resources=resources,
        settings=settings,
        internal=True,
    )
