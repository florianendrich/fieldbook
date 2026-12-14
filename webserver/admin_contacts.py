from flask import flash, redirect, render_template, url_for
from flask_login import login_required

from controller import contact_controller
from service.errors import ServiceError
from webserver import app
from webserver.forms import ContactForm


@app.route("/admin/contacts")
@login_required
def admin_contacts():
    return render_template("admin/contacts/list.html", contacts=contact_controller.list_all())


@app.route("/admin/contacts/new", methods=["GET", "POST"])
@login_required
def admin_contact_new():
    form = ContactForm()
    if form.validate_on_submit():
        try:
            contact_controller.create(form.data)
            flash("Kontakt gespeichert.", "success")
            return redirect(url_for("admin_contacts"))
        except ServiceError as e:
            flash(str(e), "danger")
    return render_template("admin/contacts/form.html", form=form, title="Neuer Kontakt")


@app.route("/admin/contacts/<int:contact_id>/edit", methods=["GET", "POST"])
@login_required
def admin_contact_edit(contact_id):
    contact = contact_controller.get(contact_id)
    form = ContactForm(obj=contact)
    if form.validate_on_submit():
        try:
            contact_controller.update(contact_id, form.data)
            flash("Kontakt gespeichert.", "success")
            return redirect(url_for("admin_contacts"))
        except ServiceError as e:
            flash(str(e), "danger")
    return render_template(
        "admin/contacts/form.html", form=form, title="Kontakt bearbeiten"
    )


@app.route("/admin/contacts/<int:contact_id>/delete", methods=["POST"])
@login_required
def admin_contact_delete(contact_id):
    try:
        contact_controller.delete(contact_id)
        flash("Kontakt gelöscht.", "success")
    except ServiceError as e:
        flash(str(e), "danger")
    return redirect(url_for("admin_contacts"))
