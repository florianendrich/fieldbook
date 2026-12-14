from service import resource_service


class ResourceController:
    def __init__(self, session):
        self.session = session

    def list_all(self):
        return resource_service.list_resources(self.session)

    def get(self, resource_id):
        return resource_service.get_resource(self.session, resource_id)

    def create(self, data):
        return resource_service.create_resource(self.session, data)

    def update(self, resource_id, data):
        return resource_service.update_resource(self.session, resource_id, data)

    def delete(self, resource_id):
        return resource_service.delete_resource(self.session, resource_id)
