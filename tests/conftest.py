"""Shared pytest fixtures.

The app wires its database at import time, so we point DATABASE_URL at a
throwaway SQLite file before anything imports the app / database package.
"""

import os
import tempfile

import pytest

_TMP_DIR = tempfile.mkdtemp(prefix="fieldbook-test-")
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP_DIR}/app-test.db"


@pytest.fixture(scope="session")
def app():
    """The Flask app, wired to the session-scoped test DB."""
    from webserver import app as flask_app

    flask_app.config["TESTING"] = True
    return flask_app


@pytest.fixture()
def client(app):
    """A test client."""
    with app.test_client() as test_client:
        yield test_client
