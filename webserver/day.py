from datetime import date as date_type, time, timedelta

from flask import redirect, render_template, url_for

from controller import resource_controller
from service import booking_service, clock, day_layout
from webserver import app


@app.route("/")
def index():
    return redirect(url_for("day", date_str=clock.today().isoformat()))


@app.route("/day/<date_str>")
def day(date_str):
    try:
        the_day = date_type.fromisoformat(date_str)
    except ValueError:
        the_day = clock.today()

    resources = [r for r in resource_controller.list_all() if r.active]
    bookings = booking_service.list_bookings_for_date(the_day)

    day_start, day_end = _day_range(bookings)
    blocks_by_resource = {
        r.id: day_layout.build_blocks(
            [b for b in bookings if b.resource_id == r.id], day_start, day_end
        )
        for r in resources
    }
    return render_template(
        "day.html",
        day=the_day,
        prev_day=the_day - timedelta(days=1),
        next_day=the_day + timedelta(days=1),
        resources=resources,
        blocks_by_resource=blocks_by_resource,
    )


def _day_range(bookings):
    start = time(7, 0)
    end = time(23, 0)
    for b in bookings:
        if b.start_time < start:
            start = b.start_time
        if b.end_time > end:
            end = b.end_time
    return start, end
