from flask import jsonify, redirect, request, url_for

from webserver import app


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/lang/<code>")
def set_lang(code):
    if code not in ("de", "en"):
        code = "de"
    resp = redirect(request.referrer or url_for("index"))
    resp.set_cookie("lang", code, max_age=60 * 60 * 24 * 365)
    return resp
