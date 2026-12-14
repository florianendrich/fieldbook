from flask import jsonify

from webserver import app


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/")
def index():
    return "fieldbook — Fußballfeld-Buchungssystem"
