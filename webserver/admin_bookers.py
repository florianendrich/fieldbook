from flask import flash, redirect, render_template, request, url_for
from flask_login import login_required

from controller import booker_controller, contact_controller
from service.errors import ServiceError
from webserver import app
from webserver.forms import BookerForm


def _booker_form(booker=None):
    form = BookerForm()
    form.contacts.choices = [(c.id, c.name) for c in contact_controller.list_all()]
    if booker is not None and request.method == "GET":
        form.name.data = booker.name
        form.kind.data = booker.kind
        form.size.data = booker.size
        form.notes.data = booker.notes
        form.active.data = booker.active
        form.contacts.data = [c.id for c in booker.contacts]
    return form


@app.route("/admin/bookers")
@login_required
def admin_bookers():
    return render_template("admin/bookers/list.html", bookers=booker_controller.list_all())


@app.route("/admin/bookers/new", methods=["GET", "POST"])
@login_required
def admin_booker_new():
    form = _booker_form()
    if form.validate_on_submit():
        try:
            booker_controller.create(form.data, contact_ids=form.contacts.data)
            flash("Bucher gespeichert.", "success")
            return redirect(url_for("admin_bookers"))
        except ServiceError as e:
            flash(str(e), "danger")
    return render_template("admin/bookers/form.html", form=form, title="Neuer Bucher")


@app.route("/admin/bookers/<int:booker_id>/edit", methods=["GET", "POST"])
@login_required
def admin_booker_edit(booker_id):
    booker = booker_controller.get(booker_id)
    form = _booker_form(booker)
    if form.validate_on_submit():
        try:
            booker_controller.update(booker_id, form.data, contact_ids=form.contacts.data)
            flash("Bucher gespeichert.", "success")
            return redirect(url_for("admin_bookers"))
        except ServiceError as e:
            flash(str(e), "danger")
    return render_template("admin/bookers/form.html", form=form, title="Bucher bearbeiten")


@app.route("/admin/bookers/<int:booker_id>/delete", methods=["POST"])
@login_required
def admin_booker_delete(booker_id):
    try:
        booker_controller.delete(booker_id)
        flash("Bucher gelöscht.", "success")
    except ServiceError as e:
        flash(str(e), "danger")
    return redirect(url_for("admin_bookers"))
