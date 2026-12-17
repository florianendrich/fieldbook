import pytest

from service import (
    booker_service,
    booking_type_service,
    contact_service,
    resource_service,
    settings_service,
)
from service.errors import ValidationError


def test_resource_crud(session):
    r = resource_service.create_resource(session, {"name": "Platz 1", "kind": "field"})
    assert r.id is not None
    assert r.divisions == "quarters"
    assert resource_service.get_resource(session, r.id).name == "Platz 1"

    resource_service.update_resource(
        session,
        r.id,
        {
            "name": "Platz A",
            "kind": "hall",
            "divisions": "halves",
            "active": False,
            "sort_order": 2,
        },
    )
    updated = resource_service.get_resource(session, r.id)
    assert updated.name == "Platz A"
    assert updated.kind == "hall"
    assert updated.divisions == "halves"
    assert updated.active is False

    resource_service.delete_resource(session, r.id)
    assert resource_service.list_resources(session) == []


def test_resource_requires_name(session):
    with pytest.raises(ValidationError):
        resource_service.create_resource(session, {"name": "  "})


def test_resource_rejects_bad_divisions(session):
    with pytest.raises(ValidationError):
        resource_service.create_resource(session, {"name": "Platz 1", "divisions": "thirds"})


def test_booking_type_crud(session):
    t = booking_type_service.create_type(session, {"name": "Training", "color": "#123456"})
    assert t.is_block is False

    booking_type_service.update_type(
        session, t.id, {"name": "Sperrung", "color": "#ff0000", "is_block": True}
    )
    assert booking_type_service.get_type(session, t.id).is_block is True

    booking_type_service.delete_type(session, t.id)
    assert booking_type_service.list_types(session) == []


def test_booker_with_contacts(session):
    c1 = contact_service.create_contact(session, {"name": "Max", "phone": "0151"})
    c2 = contact_service.create_contact(session, {"name": "Anna"})

    b = booker_service.create_booker(
        session, {"name": "1. Mannschaft", "kind": "team", "size": 25}, contact_ids=[c1.id, c2.id]
    )
    assert len(b.contacts) == 2

    booker_service.update_booker(
        session, b.id, {"name": "1. Mannschaft", "kind": "team", "size": 25}, contact_ids=[c1.id]
    )
    assert len(booker_service.get_booker(session, b.id).contacts) == 1


def test_contact_requires_name(session):
    with pytest.raises(ValidationError):
        contact_service.create_contact(session, {"name": ""})


def test_settings_singleton_and_update(session):
    s = settings_service.get_settings(session)
    assert s.id == 1 and s.grid_minutes == 15

    settings_service.update_settings(
        session,
        {
            "grid_minutes": 30,
            "region": "DE-BY",
            "club_name": "FV Test",
            "color_primary": "#111111",
            "color_secondary": "#222222",
            "public_show_booker": False,
            "public_show_contact_name": True,
            "public_show_contact_phone": False,
            "public_show_contact_email": False,
            "public_show_size": False,
        },
    )
    s2 = settings_service.get_settings(session)
    assert s2.grid_minutes == 30
    assert s2.club_name == "FV Test"
    assert s2.public_show_booker is False
    assert s2.public_show_contact_name is True
