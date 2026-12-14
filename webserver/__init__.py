from flask import Flask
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


# Register routes after `app` exists (avoids circular imports).
from . import base  # noqa: E402, F401
