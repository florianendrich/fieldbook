from flask import flash, redirect, render_template, url_for
from flask_login import login_required

from controller import (
    booker_controller,
    booking_type_controller,
    contact_controller,
    resource_controller,
    series_controller,
)
from service.errors import ServiceError
from webserver import app
from webserver.forms import BookingSeriesForm


def _series_form():
    form = BookingSeriesForm()
    resources = [r for r in resource_controller.list_all() if r.active]
    form.resource_id.choices = [(r.id, r.name) for r in resources]
    form.type_id.choices = [(t.id, t.name) for t in booking_type_controller.list_all()]
    form.booker_id.choices = [("", "-")] + [(b.id, b.name) for b in booker_controller.list_all()]
    form.contact_id.choices = [("", "-")] + [(c.id, c.name) for c in contact_controller.list_all()]
    form.areas.data = form.areas.data or []
    return form, {str(r.id): r.divisions for r in resources}


def _series_data(form):
    data = dict(form.data)
    mask = 0
    for q in form.areas.data or []:
        mask |= q
    data["areas_mask"] = mask
    return data


@app.route("/admin/series")
@login_required
def admin_series():
    return render_template("admin/series/list.html", series_list=series_controller.list_all())


@app.route("/admin/series/new", methods=["GET", "POST"])
@login_required
def admin_series_new():
    form, resource_divisions = _series_form()
    preview = None
    if form.validate_on_submit():
        data = _series_data(form)
        try:
            if form.confirm.data:
                _series, created, skipped = series_controller.create(data)
                flash(
                    f"Serie angelegt: {created} Buchungen erzeugt, {len(skipped)} übersprungen.",
                    "success",
                )
                return redirect(url_for("admin_series"))
            preview = series_controller.preview(data)
        except ServiceError as e:
            flash(str(e), "danger")
    return render_template(
        "admin/series/form.html",
        form=form,
        resource_divisions=resource_divisions,
        title="Neue Serie",
        preview=preview,
    )


@app.route("/admin/series/<int:series_id>")
@login_required
def admin_series_detail(series_id):
    series = series_controller.get(series_id)
    occurrences = series_controller.list_occurrences(series_id)
    return render_template("admin/series/detail.html", series=series, occurrences=occurrences)


@app.route("/admin/series/<int:series_id>/delete", methods=["POST"])
@login_required
def admin_series_delete(series_id):
    try:
        series_controller.delete(series_id)
        flash("Serie gelöscht.", "success")
    except ServiceError as e:
        flash(str(e), "danger")
    return redirect(url_for("admin_series"))
