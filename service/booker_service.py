from sqlalchemy import select

from database.models.booker import Booker
from database.models.contact import Contact
from service.errors import NotFoundError, ValidationError


def list_bookers(session):
    return session.scalars(select(Booker).order_by(Booker.name)).all()


def get_booker(session, booker_id):
    booker = session.get(Booker, booker_id)
    if booker is None:
        raise NotFoundError("Bucher nicht gefunden.")
    return booker


def create_booker(session, data, contact_ids=None):
    booker = Booker()
    _apply(booker, data)
    booker.contacts = _contacts_by_ids(session, contact_ids)
    session.add(booker)
    session.commit()
    return booker


def update_booker(session, booker_id, data, contact_ids=None):
    booker = get_booker(session, booker_id)
    _apply(booker, data)
    booker.contacts = _contacts_by_ids(session, contact_ids)
    session.commit()
    return booker


def delete_booker(session, booker_id):
    booker = get_booker(session, booker_id)
    session.delete(booker)
    session.commit()


def _apply(booker, data):
    booker.name = (data.get("name") or "").strip()
    booker.kind = data.get("kind") or "team"
    booker.size = data.get("size") or None
    booker.notes = data.get("notes") or None
    booker.active = bool(data.get("active", True))
    if not booker.name:
        raise ValidationError({"name": "Name ist erforderlich."})


def _contacts_by_ids(session, contact_ids):
    if not contact_ids:
        return []
    return session.scalars(select(Contact).where(Contact.id.in_(contact_ids))).all()
