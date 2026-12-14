from service import booker_service


class BookerController:
    def __init__(self, session):
        self.session = session

    def list_all(self):
        return booker_service.list_bookers(self.session)

    def get(self, booker_id):
        return booker_service.get_booker(self.session, booker_id)

    def create(self, data, contact_ids=None):
        return booker_service.create_booker(self.session, data, contact_ids)

    def update(self, booker_id, data, contact_ids=None):
        return booker_service.update_booker(self.session, booker_id, data, contact_ids)

    def delete(self, booker_id):
        return booker_service.delete_booker(self.session, booker_id)
