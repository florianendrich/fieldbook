import re

import pytest

from database import database_controller
from database.models.contact import Contact
from service import auth_service

PASSWORD = "secret1234"


@pytest.fixture(autouse=True)
def _reset_limiter():
    auth_service.reset_attempts()
    yield
    auth_service.reset_attempts()


def _login(client):
    auth_service.create_user(database_controller.session, "admin@example.com", PASSWORD)
    client.post("/login", data={"email": "admin@example.com", "password": PASSWORD})


@pytest.mark.parametrize(
    "path",
    ["/admin/resources", "/admin/types", "/admin/bookers", "/admin/contacts", "/admin/settings"],
)
def test_admin_pages_load(client, path):
    _login(client)
    assert client.get(path).status_code == 200


def test_create_resource_flow(client):
    _login(client)
    resp = client.post(
        "/admin/resources/new",
        data={"name": "Platz 1", "kind": "field", "size": "105 x 68 m", "sort_order": "0"},
    )
    assert resp.status_code == 302
    assert "Platz 1" in client.get("/admin/resources").get_data(as_text=True)


def test_settings_save(client):
    _login(client)
    resp = client.post(
        "/admin/settings",
        data={"grid_minutes": "30", "region": "DE-BY", "club_name": "FV Test"},
    )
    assert resp.status_code == 302
    assert "FV Test" in client.get("/admin/settings").get_data(as_text=True)


def test_boolean_fields_render_as_checkboxes(client):
    _login(client)
    for path in ("/admin/resources/new", "/admin/types/new", "/admin/settings"):
        html = client.get(path).get_data(as_text=True)
        assert 'type="checkbox"' in html
        assert 'type="None"' not in html


def test_booker_form_renders_contacts_multiselect(client):
    _login(client)
    session = database_controller.session
    session.add_all([Contact(name="Max"), Contact(name="Anna")])
    session.commit()

    html = client.get("/admin/bookers/new").get_data(as_text=True)
    assert 'class="multi-select"' in html
    assert 'name="contacts"' in html
    assert 'type="checkbox" name="contacts"' not in html
    assert "Max" in html
    assert "Anna" in html


def test_booking_and_series_forms_render_booker_dependent_fields(client):
    _login(client)
    for path in ("/admin/bookings/new", "/admin/series/new"):
        html = client.get(path).get_data(as_text=True)
        assert 'data-booker-dependent="booker_id"' in html
        assert 'class="multi-select"' in html
        assert "multiselect.js" in html


def test_admin_nav_shown_on_public_day_when_authenticated(client):
    _login(client)
    html = client.get("/day/2026-12-14").get_data(as_text=True)
    assert "/admin/series" in html
    assert "/admin/bookings" not in html
    assert "Abmelden" in html
    assert 'name="csrf_token"' in html


def test_admin_nav_hidden_on_public_day_when_anonymous(client):
    html = client.get("/day/2026-12-14").get_data(as_text=True)
    assert "/admin/series" not in html
    assert "Abmelden" not in html


def test_admin_nav_kept_on_week_and_month_when_authenticated(client):
    _login(client)
    assert "/admin/series" in client.get("/week/2026-12-14").get_data(as_text=True)
    assert "/admin/series" in client.get("/month/2026-12").get_data(as_text=True)


def test_admin_bookings_nav_lands_on_day_view(client):
    _login(client)
    html = client.get("/day/2026-12-14").get_data(as_text=True)
    assert "/admin/bookings" not in html
    assert '>Buchungen</a>' in html
    assert re.search(r'href="/day/[0-9-]+"[^>]*>Buchungen</a>', html)
