import pytest

from database import database_controller
from service import auth_service
from service.errors import ValidationError

PASSWORD = "secret1234"  # >= MIN_PASSWORD_LENGTH (10)


@pytest.fixture(autouse=True)
def _reset_limiter():
    auth_service.reset_attempts()
    yield
    auth_service.reset_attempts()


def _create_admin(email="admin@example.com", password=PASSWORD):
    auth_service.create_user(database_controller.session, email, password)


def _login(client, email="admin@example.com", password=PASSWORD, **extra):
    return client.post("/login", data={"email": email, "password": password, **extra})


def test_login_page_loads(client):
    assert client.get("/login").status_code == 200


def test_unauthenticated_redirects_to_login(client):
    resp = client.get("/admin")
    assert resp.status_code == 302
    assert resp.headers["Location"].startswith("/login")


def test_login_success_and_logout(client):
    _create_admin()

    resp = _login(client)
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/admin"
    assert client.get("/admin").status_code == 200

    resp = client.post("/logout")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/login"
    assert client.get("/admin").status_code == 302


def test_login_wrong_password(client):
    _create_admin()
    assert _login(client, password="wrong-password").status_code == 200  # re-renders form
    assert client.get("/admin").status_code == 302  # still logged out


@pytest.mark.parametrize("target", ["//evil.com", "https://evil.com", "\\evil.com"])
def test_login_blocks_open_redirect(client, target):
    _create_admin()
    resp = _login(client, next=target)
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/admin"


def test_login_honors_valid_next(client):
    _create_admin()
    resp = _login(client, next="/")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/"


def test_password_min_length_enforced():
    with pytest.raises(ValidationError):
        auth_service.create_user(database_controller.session, "x@example.com", "short")


def test_rate_limiting_locks_out(client):
    _create_admin()
    for _ in range(auth_service.MAX_ATTEMPTS):
        assert _login(client, password="wrong-password").status_code == 200
    # Even the correct password is rejected until the window expires.
    assert _login(client).status_code == 200
    assert client.get("/admin").status_code == 302


def test_csrf_rejects_post_without_token(client):
    from webserver import app as flask_app

    flask_app.config["WTF_CSRF_ENABLED"] = True
    try:
        resp = client.post("/login", data={"email": "admin@example.com", "password": PASSWORD})
        assert resp.status_code == 302
        assert resp.headers["Location"].startswith("/login")
    finally:
        flask_app.config["WTF_CSRF_ENABLED"] = False
