from sqlalchemy import select

from database.models.contact import Contact
from service.errors import NotFoundError, ValidationError


def list_contacts(session):
    return session.scalars(select(Contact).order_by(Contact.name)).all()


def contacts_by_ids(session, contact_ids):
    """Resolve a list of contact ids to Contact objects (empty for empty/None)."""
    if not contact_ids:
        return []
    return session.scalars(select(Contact).where(Contact.id.in_(contact_ids))).all()


def get_contact(session, contact_id):
    contact = session.get(Contact, contact_id)
    if contact is None:
        raise NotFoundError("Kontakt nicht gefunden.")
    return contact


def create_contact(session, data):
    contact = Contact()
    _apply(contact, data)
    session.add(contact)
    session.commit()
    return contact


def update_contact(session, contact_id, data):
    contact = get_contact(session, contact_id)
    _apply(contact, data)
    session.commit()
    return contact


def delete_contact(session, contact_id):
    contact = get_contact(session, contact_id)
    session.delete(contact)
    session.commit()


def _apply(contact, data):
    contact.name = (data.get("name") or "").strip()
    contact.phone = data.get("phone") or None
    contact.email = data.get("email") or None
    contact.notes = data.get("notes") or None
    if not contact.name:
        raise ValidationError({"name": "Name ist erforderlich."})
