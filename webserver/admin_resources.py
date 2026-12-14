from flask import flash, redirect, render_template, url_for
from flask_login import login_required

from controller import resource_controller
from service.errors import ServiceError
from webserver import app
from webserver.forms import ResourceForm


@app.route("/admin/resources")
@login_required
def admin_resources():
    return render_template("admin/resources/list.html", resources=resource_controller.list_all())


@app.route("/admin/resources/new", methods=["GET", "POST"])
@login_required
def admin_resource_new():
    form = ResourceForm()
    if form.validate_on_submit():
        try:
            resource_controller.create(form.data)
            flash("Ressource gespeichert.", "success")
            return redirect(url_for("admin_resources"))
        except ServiceError as e:
            flash(str(e), "danger")
    return render_template("admin/resources/form.html", form=form, title="Neue Ressource")


@app.route("/admin/resources/<int:resource_id>/edit", methods=["GET", "POST"])
@login_required
def admin_resource_edit(resource_id):
    resource = resource_controller.get(resource_id)
    form = ResourceForm(obj=resource)
    if form.validate_on_submit():
        try:
            resource_controller.update(resource_id, form.data)
            flash("Ressource gespeichert.", "success")
            return redirect(url_for("admin_resources"))
        except ServiceError as e:
            flash(str(e), "danger")
    return render_template(
        "admin/resources/form.html", form=form, title="Ressource bearbeiten"
    )


@app.route("/admin/resources/<int:resource_id>/delete", methods=["POST"])
@login_required
def admin_resource_delete(resource_id):
    try:
        resource_controller.delete(resource_id)
        flash("Ressource gelöscht.", "success")
    except ServiceError as e:
        flash(str(e), "danger")
    return redirect(url_for("admin_resources"))
