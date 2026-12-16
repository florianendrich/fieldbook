import calendar
from datetime import date, time, timedelta

from flask import abort, redirect, render_template, request, url_for

from controller import (
    booker_controller,
    booking_controller,
    booking_type_controller,
    resource_controller,
    settings_controller,
)
from service import clock, day_layout, public_queries
from webserver import app


def _parse_date(value):
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        return clock.today()


def _filter_args():
    return (
        request.args.get("booker_id", type=int),
        request.args.get("type_id", type=int),
    )


def _public_bookings(bookings, settings, booker_id=None, type_id=None):
    result = []
    for b in bookings:
        if not b.show_public:
            continue
        if booker_id is not None and b.booker_id != booker_id:
            continue
        if type_id is not None and b.type_id != type_id:
            continue
        result.append(public_queries.to_public(b, settings))
    return result


def _filter_context():
    bookers = booker_controller.list_all()
    types = booking_type_controller.list_all()
    booker_id, type_id = _filter_args()
    return bookers, types, booker_id, type_id


def _day_range(bookings):
    start = time(7, 0)
    end = time(23, 0)
    for b in bookings:
        if b.start_time < start:
            start = b.start_time
        if b.end_time > end:
            end = b.end_time
    return start, end


@app.route("/")
def index():
    return redirect(url_for("day", date_str=clock.today().isoformat()))


@app.route("/day/<date_str>")
def day(date_str):
    the_day = _parse_date(date_str)
    settings = settings_controller.get()
    bookers, types, booker_id, type_id = _filter_context()

    bookings = booking_controller.list_for_date(the_day)
    public = _public_bookings(bookings, settings, booker_id, type_id)

    resources = [r for r in resource_controller.list_all() if r.active]
    day_start, day_end = _day_range(bookings)
    blocks_by_resource = {
        r.id: day_layout.build_blocks(
            [p for p in public if p.resource_id == r.id], day_start, day_end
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
        bookers=bookers,
        types=types,
        booker_id=booker_id,
        type_id=type_id,
    )


@app.route("/week/<date_str>")
def week(date_str):
    the_day = _parse_date(date_str)
    monday = the_day - timedelta(days=the_day.weekday())
    settings = settings_controller.get()
    bookers, types, booker_id, type_id = _filter_context()

    days = [monday + timedelta(days=i) for i in range(7)]
    bookings = booking_controller.list_between(monday, monday + timedelta(days=6))
    by_day = {
        d: _public_bookings([b for b in bookings if b.date == d], settings, booker_id, type_id)
        for d in days
    }
    return render_template(
        "week.html",
        monday=monday,
        day=the_day,
        days=days,
        by_day=by_day,
        prev_week=the_day - timedelta(days=7),
        next_week=the_day + timedelta(days=7),
        today=clock.today(),
        bookers=bookers,
        types=types,
        booker_id=booker_id,
        type_id=type_id,
    )


def _month_weeks(first):
    start = first - timedelta(days=first.weekday())
    return [[start + timedelta(days=7 * w + d) for d in range(7)] for w in range(6)]


def _add_months_clamped(anchor, delta):
    month = anchor.month - 1 + delta
    year = anchor.year + month // 12
    month = month % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(anchor.day, last_day))


def _parse_month_anchor(value):
    """Parse 'YYYY-MM' or 'YYYY-MM-DD' into an anchor date within that month."""
    parts = (value or "").split("-")
    try:
        nums = [int(p) for p in parts]
        if len(nums) == 2:
            year, month_num, day = nums[0], nums[1], 1
        elif len(nums) == 3:
            year, month_num, day = nums
        else:
            return clock.today().replace(day=1)
        last_day = calendar.monthrange(year, month_num)[1]
        return date(year, month_num, min(max(day, 1), last_day))
    except (ValueError, TypeError):
        return clock.today().replace(day=1)


@app.route("/month/<date_str>")
def month(date_str):
    anchor = _parse_month_anchor(date_str)
    first = anchor.replace(day=1)

    settings = settings_controller.get()
    bookers, types, booker_id, type_id = _filter_context()

    weeks = _month_weeks(first)
    grid_start = weeks[0][0]
    grid_end = weeks[-1][-1]
    bookings = booking_controller.list_between(grid_start, grid_end)

    by_day = {}
    for week in weeks:
        for d in week:
            by_day[d] = _public_bookings(
                [b for b in bookings if b.date == d], settings, booker_id, type_id
            )

    return render_template(
        "month.html",
        first=first,
        day=anchor,
        weeks=weeks,
        by_day=by_day,
        prev_month=_add_months_clamped(anchor, -1),
        next_month=_add_months_clamped(anchor, 1),
        today=clock.today(),
        bookers=bookers,
        types=types,
        booker_id=booker_id,
        type_id=type_id,
    )


@app.route("/booking/<int:booking_id>")
def booking_detail(booking_id):
    booking = booking_controller.get(booking_id)
    if not booking.show_public:
        abort(404)
    settings = settings_controller.get()
    return render_template("booking_detail.html", b=public_queries.to_public(booking, settings))
