import calendar
from datetime import date, time, timedelta

from flask import abort, redirect, render_template, request, url_for
from flask_login import current_user

from controller import (
    booker_controller,
    booking_controller,
    booking_type_controller,
    resource_controller,
    settings_controller,
)
from service import areas, clock, day_layout, public_queries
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


def _visible_bookings(bookings, settings, booker_id=None, type_id=None, internal=False):
    result = []
    for b in bookings:
        if not internal and not b.show_public:
            continue
        if booker_id is not None and b.booker_id != booker_id:
            continue
        if type_id is not None and b.type_id != type_id:
            continue
        result.append(public_queries.to_public(b, settings, internal=internal))
    return result


def _is_admin():
    return current_user.is_authenticated


def _filter_context():
    bookers = booker_controller.list_all()
    types = booking_type_controller.list_all()
    booker_id, type_id = _filter_args()
    return bookers, types, booker_id, type_id


def _minutes(t) -> int:
    return t.hour * 60 + t.minute


def _day_range(bookings, grid_minutes) -> tuple[time, time]:
    """Fixed-ish day window: 07:00-23:00, expanded to any booking, snapped to grid."""
    start = time(7, 0)
    end = time(23, 0)
    for b in bookings:
        if b.start_time < start:
            start = b.start_time
        if b.end_time > end:
            end = b.end_time
    step = max(1, grid_minutes)
    start_m = (_minutes(start) // step) * step
    end_m = ((_minutes(end) + step - 1) // step) * step
    return time(start_m // 60, start_m % 60), time(end_m // 60, end_m % 60)


def _grid(day_start, day_end, grid_minutes) -> dict:
    """Hour labels + gridline ticks (px offsets, 1px = 1 minute) for the day body."""
    start_m = _minutes(day_start)
    end_m = _minutes(day_end)
    total = end_m - start_m

    hours = []
    m = (start_m + 59) // 60 * 60
    while m <= end_m:
        hours.append({"top_px": m - start_m, "label": f"{m // 60:02d}:00"})
        m += 60

    minors = []
    step = max(1, grid_minutes)
    if step < 60:
        m = start_m
        while m <= end_m:
            if m % 60 != 0:
                minors.append(m - start_m)
            m += step

    return {
        "hours": hours,
        "minors": minors,
        "total_minutes": total,
        "start_minutes": start_m,
        "grid_minutes": max(1, grid_minutes),
    }


@app.route("/")
def index():
    return redirect(url_for("day", date_str=clock.today().isoformat()))


@app.route("/day/<date_str>")
def day(date_str):
    the_day = _parse_date(date_str)
    settings = settings_controller.get()
    bookers, types, booker_id, type_id = _filter_context()
    is_admin = _is_admin()

    bookings = booking_controller.list_for_date(the_day)
    visible = _visible_bookings(bookings, settings, booker_id, type_id, internal=is_admin)

    resources = [r for r in resource_controller.list_all() if r.active]
    day_start, day_end = _day_range(bookings, settings.grid_minutes)
    grid = _grid(day_start, day_end, settings.grid_minutes)

    blocks_by_resource = {
        r.id: day_layout.build_blocks(
            [p for p in visible if p.resource_id == r.id],
            day_start,
            day_end,
            r.divisions,
        )
        for r in resources
    }
    lane_counts = {r.id: areas.lane_count(r.divisions) for r in resources}
    lane_labels = {r.id: areas.lane_labels(r.divisions) for r in resources}

    return render_template(
        "day.html",
        day=the_day,
        prev_day=the_day - timedelta(days=1),
        next_day=the_day + timedelta(days=1),
        resources=resources,
        blocks_by_resource=blocks_by_resource,
        lane_counts=lane_counts,
        lane_labels=lane_labels,
        grid=grid,
        bookers=bookers,
        types=types,
        booker_id=booker_id,
        type_id=type_id,
        is_admin=is_admin,
    )


@app.route("/week/<date_str>")
def week(date_str):
    the_day = _parse_date(date_str)
    monday = the_day - timedelta(days=the_day.weekday())
    settings = settings_controller.get()
    bookers, types, booker_id, type_id = _filter_context()
    is_admin = _is_admin()

    days = [monday + timedelta(days=i) for i in range(7)]
    bookings = booking_controller.list_between(monday, monday + timedelta(days=6))
    by_day = {
        d: _visible_bookings(
            [b for b in bookings if b.date == d], settings, booker_id, type_id, internal=is_admin
        )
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
        is_admin=is_admin,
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
    is_admin = _is_admin()

    weeks = _month_weeks(first)
    grid_start = weeks[0][0]
    grid_end = weeks[-1][-1]
    bookings = booking_controller.list_between(grid_start, grid_end)

    by_day = {}
    for week in weeks:
        for d in week:
            by_day[d] = _visible_bookings(
                [b for b in bookings if b.date == d],
                settings,
                booker_id,
                type_id,
                internal=is_admin,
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
        is_admin=is_admin,
    )


@app.route("/booking/<int:booking_id>")
def booking_detail(booking_id):
    booking = booking_controller.get(booking_id)
    if not booking.show_public:
        abort(404)
    settings = settings_controller.get()
    return render_template("booking_detail.html", b=public_queries.to_public(booking, settings))
