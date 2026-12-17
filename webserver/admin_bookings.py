from datetime import date, datetime, timedelta

from flask import flash, redirect, render_template, request, url_for
from flask_login import login_required

from controller import (
    booker_controller,
    booking_controller,
    booking_type_controller,
    contact_controller,
    resource_controller,
)
from service import areas, clock
from service.errors import ServiceError
from webserver import app
from webserver.forms import BookingForm

DEFAULT_DURATION = timedelta(minutes=90)


def _booking_form(booking=None, date_str=None, resource_id=None, start_str=None):
    form = BookingForm()
    resources = [r for r in resource_controller.list_all() if r.active]
    form.resource_id.choices = [(r.id, r.name) for r in resources]
    form.type_id.choices = [(t.id, t.name) for t in booking_type_controller.list_all()]
    form.booker_id.choices = [("", "-")] + [(b.id, b.name) for b in booker_controller.list_all()]
    form.contact_id.choices = [("", "-")] + [(c.id, c.name) for c in contact_controller.list_all()]

    if request.method == "GET":
        if booking is not None:
            form.resource_id.data = booking.resource_id
            form.type_id.data = booking.type_id
            form.areas.data = areas.option_by_mask(
                booking.resource.divisions, booking.areas_mask
            )
            form.date.data = booking.date
            form.start_time.data = booking.start_time
            form.end_time.data = booking.end_time
            form.title.data = booking.title
            form.booker_id.data = booking.booker_id
            form.contact_id.data = booking.contact_id
            form.size.data = booking.size
            form.internal_note.data = booking.internal_note
            form.public_note.data = booking.public_note
            form.show_public.data = booking.show_public
        else:
            if date_str:
                form.date.data = date.fromisoformat(date_str)
            if resource_id is not None:
                form.resource_id.data = resource_id
                divisions = next(
                    (r.divisions for r in resources if r.id == resource_id), "quarters"
                )
                form.areas.data = areas.option_by_mask(divisions, areas.WHOLE)
            if start_str:
                try:
                    start = datetime.strptime(start_str, "%H:%M").time()
                    end = (datetime.combine(date.today(), start) + DEFAULT_DURATION).time()
                    form.start_time.data = start
                    form.end_time.data = end
                except ValueError:
                    pass
    form.areas.data = form.areas.data or []
    return form, {str(r.id): r.divisions for r in resources}


def _booking_data(form):
    data = dict(form.data)
    mask = 0
    for q in form.areas.data or []:
        mask |= q
    data["areas_mask"] = mask
    return data


@app.route("/admin/bookings")
@login_required
def admin_bookings():
    date_str = request.args.get("date") or clock.today().isoformat()
    try:
        day = date.fromisoformat(date_str)
    except ValueError:
        day = clock.today()
    return render_template(
        "admin/bookings/list.html", day=day, bookings=booking_controller.list_for_date(day)
    )


@app.route("/admin/bookings/new", methods=["GET", "POST"])
@login_required
def admin_booking_new():
    back_url = request.referrer or url_for("admin_bookings")
    form, resource_divisions = _booking_form(
        date_str=request.args.get("date"),
        resource_id=request.args.get("resource_id", type=int),
        start_str=request.args.get("start"),
    )
    if form.validate_on_submit():
        try:
            booking_controller.create(_booking_data(form))
            flash("Buchung gespeichert.", "success")
            return redirect(url_for("day", date_str=form.date.data.isoformat()))
        except ServiceError as e:
            flash(str(e), "danger")
    return render_template(
        "admin/bookings/form.html",
        form=form,
        resource_divisions=resource_divisions,
        title="Neue Buchung",
        back_url=back_url,
        booking_id=None,
    )


@app.route("/admin/bookings/<int:booking_id>/edit", methods=["GET", "POST"])
@login_required
def admin_booking_edit(booking_id):
    booking = booking_controller.get(booking_id)
    back_url = request.referrer or url_for("admin_bookings")
    form, resource_divisions = _booking_form(booking=booking)
    if form.validate_on_submit():
        try:
            booking_controller.update(booking_id, _booking_data(form))
            flash("Buchung gespeichert.", "success")
            return redirect(url_for("day", date_str=form.date.data.isoformat()))
        except ServiceError as e:
            flash(str(e), "danger")
    return render_template(
        "admin/bookings/form.html",
        form=form,
        resource_divisions=resource_divisions,
        title="Buchung bearbeiten",
        back_url=back_url,
        booking_id=booking_id,
    )


@app.route("/admin/bookings/<int:booking_id>/delete", methods=["POST"])
@login_required
def admin_booking_delete(booking_id):
    try:
        booking = booking_controller.get(booking_id)
        if booking.series_id is not None:
            # A series occurrence is owned by the series; skip it instead of
            # hard-deleting so the slot is freed but the link stays intact.
            booking_controller.cancel(booking_id)
            flash("Buchung ausgelassen (Slot freigegeben).", "success")
        else:
            booking_controller.delete(booking_id)
            flash("Buchung gelöscht.", "success")
    except ServiceError as e:
        flash(str(e), "danger")
    return redirect(request.referrer or url_for("admin_bookings"))


@app.route("/admin/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def admin_booking_cancel(booking_id):
    try:
        booking_controller.cancel(booking_id)
        flash("Buchung ausgelassen (Slot freigegeben).", "success")
    except ServiceError as e:
        flash(str(e), "danger")
    return redirect(request.referrer or url_for("admin_bookings"))


@app.route("/admin/bookings/<int:booking_id>/reactivate", methods=["POST"])
@login_required
def admin_booking_reactivate(booking_id):
    try:
        booking_controller.reactivate(booking_id)
        flash("Buchung wieder aktiviert.", "success")
    except ServiceError as e:
        flash(str(e), "danger")
    return redirect(request.referrer or url_for("admin_bookings"))
