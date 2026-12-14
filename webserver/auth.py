from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from flask_wtf import FlaskForm
from flask_wtf.csrf import CSRFError
from wtforms import HiddenField, PasswordField, StringField
from wtforms.validators import DataRequired, Email

from controller import auth_controller
from database import database_controller
from database.models.user import User
from webserver import app, login_manager


class LoginForm(FlaskForm):
    email = StringField("E-Mail", validators=[DataRequired(), Email()])
    password = PasswordField("Passwort", validators=[DataRequired()])
    next = HiddenField()


def _safe_redirect_target(target):
    """Allow only local relative paths; block //host and backslash tricks."""
    if not target or not target.startswith("/") or target.startswith("//") or "\\" in target:
        return None
    return target


@login_manager.user_loader
def load_user(user_id):
    try:
        return database_controller.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None


@app.errorhandler(CSRFError)
def handle_csrf_error(e):
    flash("Deine Sitzung ist abgelaufen oder ungültig. Bitte melde dich erneut an.", "warning")
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin_index"))

    form = LoginForm(next=request.args.get("next"))
    if form.validate_on_submit():
        email = form.email.data
        if auth_controller.is_locked_out(email):
            form.email.errors.append("Zu viele Fehlversuche. Bitte versuche es später erneut.")
        else:
            user = auth_controller.authenticate(email, form.password.data)
            if user is None:
                auth_controller.record_failure(email)
                form.email.errors.append("E-Mail oder Passwort ist falsch.")
            else:
                auth_controller.clear_attempts(email)
                login_user(user)
                return redirect(_safe_redirect_target(form.next.data) or url_for("admin_index"))

    return render_template("auth/login.html", form=form)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))
