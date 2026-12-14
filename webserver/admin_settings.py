from flask import flash, redirect, render_template, url_for
from flask_login import login_required

from controller import settings_controller
from webserver import app
from webserver.forms import SettingsForm


@app.route("/admin/settings", methods=["GET", "POST"])
@login_required
def admin_settings():
    settings = settings_controller.get()
    form = SettingsForm(obj=settings)
    if form.validate_on_submit():
        settings_controller.update(form.data)
        flash("Einstellungen gespeichert.", "success")
        return redirect(url_for("admin_settings"))
    return render_template("admin/settings/form.html", form=form)
