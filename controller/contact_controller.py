from service import contact_service


class ContactController:
    def __init__(self, session):
        self.session = session

    def list_all(self):
        return contact_service.list_contacts(self.session)

    def get(self, contact_id):
        return contact_service.get_contact(self.session, contact_id)

    def create(self, data):
        return contact_service.create_contact(self.session, data)

    def update(self, contact_id, data):
        return contact_service.update_contact(self.session, contact_id, data)

    def delete(self, contact_id):
        return contact_service.delete_contact(self.session, contact_id)
