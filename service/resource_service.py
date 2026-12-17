from sqlalchemy import select

from database.models.resource import Resource
from service.errors import NotFoundError, ValidationError


def list_resources(session):
    return session.scalars(select(Resource).order_by(Resource.sort_order, Resource.name)).all()


def get_resource(session, resource_id):
    resource = session.get(Resource, resource_id)
    if resource is None:
        raise NotFoundError("Ressource nicht gefunden.")
    return resource


def create_resource(session, data):
    resource = Resource()
    _apply(resource, data)
    session.add(resource)
    session.commit()
    return resource


def update_resource(session, resource_id, data):
    resource = get_resource(session, resource_id)
    _apply(resource, data)
    session.commit()
    return resource


def delete_resource(session, resource_id):
    resource = get_resource(session, resource_id)
    session.delete(resource)
    session.commit()


def _apply(resource, data):
    resource.name = (data.get("name") or "").strip()
    resource.kind = data.get("kind") or "field"
    resource.size = data.get("size") or None
    resource.divisions = data.get("divisions") or "quarters"
    resource.active = bool(data.get("active", True))
    resource.sort_order = int(data.get("sort_order") or 0)
    if not resource.name:
        raise ValidationError({"name": "Name ist erforderlich."})
    if resource.divisions not in ("quarters", "halves", "none"):
        raise ValidationError({"divisions": "Ungültige Teilbarkeit."})
