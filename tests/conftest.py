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
    from database import database_controller
    from database.models.base import Base
    from webserver import app as flask_app

    Base.metadata.create_all(database_controller.engine)
    flask_app.config["TESTING"] = True
    flask_app.config["WTF_CSRF_ENABLED"] = False
    return flask_app


@pytest.fixture()
def client(app):
    """A test client with tables reset before each test."""
    from database import database_controller
    from database.models.base import Base

    database_controller.session.close()
    Base.metadata.drop_all(database_controller.engine)
    Base.metadata.create_all(database_controller.engine)
    with app.test_client() as test_client:
        yield test_client
    database_controller.session.close()


@pytest.fixture()
def session(tmp_path):
    """A fresh SQLAlchemy session bound to a per-test temporary SQLite DB."""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    import database.models  # noqa: F401  (registers all tables on Base.metadata)
    from database.models.base import Base

    engine = create_engine(f"sqlite:///{tmp_path}/test.db")
    Base.metadata.create_all(engine)
    db_session = sessionmaker(bind=engine)()
    try:
        yield db_session
    finally:
        db_session.close()
        engine.dispose()
