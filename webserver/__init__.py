from flask import Flask, request
from flask_babel import Babel
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from werkzeug.middleware.proxy_fix import ProxyFix

from config import config

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY
app.config["DEBUG"] = config.DEBUG
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = config.SESSION_COOKIE_SECURE

# We run behind a reverse proxy (nginx) in production; trust its forwarded headers.
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)


@app.after_request
def add_no_store_headers(response):
    response.headers["Cache-Control"] = "no-store"
    return response


login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Bitte melde dich an."
login_manager.login_message_category = "warning"

csrf = CSRFProtect(app)

babel = Babel()


def get_locale():
    return request.cookies.get("lang") or "de"


babel.init_app(app, locale_selector=get_locale)


@app.context_processor
def inject_settings():
    """Expose app settings (club name, brand colors) and current locale
    to every template."""
    from controller import settings_controller

    return {"settings": settings_controller.get(), "current_lang": get_locale()}


@app.context_processor
def inject_today():
    """Expose today's date (Europe/Berlin) to every template."""
    from service import clock

    return {"today": clock.today()}


# Register routes and CLI commands after `app` exists (avoids circular imports).
from . import (  # noqa: E402, F401
    admin,
    admin_bookers,
    admin_bookings,
    admin_contacts,
    admin_resources,
    admin_series,
    admin_settings,
    admin_types,
    auth,
    base,
    cli,
    day,
    filters,
    print,
)
