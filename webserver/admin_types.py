from flask import flash, redirect, render_template, url_for
from flask_login import login_required

from controller import booking_type_controller
from service.errors import ServiceError
from webserver import app
from webserver.forms import BookingTypeForm


@app.route("/admin/types")
@login_required
def admin_types():
    return render_template(
        "admin/types/list.html", types=booking_type_controller.list_all()
    )


@app.route("/admin/types/new", methods=["GET", "POST"])
@login_required
def admin_type_new():
    form = BookingTypeForm()
    if form.validate_on_submit():
        try:
            booking_type_controller.create(form.data)
            flash("Buchungsart gespeichert.", "success")
            return redirect(url_for("admin_types"))
        except ServiceError as e:
            flash(str(e), "danger")
    return render_template("admin/types/form.html", form=form, title="Neue Buchungsart")


@app.route("/admin/types/<int:type_id>/edit", methods=["GET", "POST"])
@login_required
def admin_type_edit(type_id):
    booking_type = booking_type_controller.get(type_id)
    form = BookingTypeForm(obj=booking_type)
    if form.validate_on_submit():
        try:
            booking_type_controller.update(type_id, form.data)
            flash("Buchungsart gespeichert.", "success")
            return redirect(url_for("admin_types"))
        except ServiceError as e:
            flash(str(e), "danger")
    return render_template(
        "admin/types/form.html", form=form, title="Buchungsart bearbeiten"
    )


@app.route("/admin/types/<int:type_id>/delete", methods=["POST"])
@login_required
def admin_type_delete(type_id):
    try:
        booking_type_controller.delete(type_id)
        flash("Buchungsart gelöscht.", "success")
    except ServiceError as e:
        flash(str(e), "danger")
    return redirect(url_for("admin_types"))
