from service import booking_type_service


class BookingTypeController:
    def __init__(self, session):
        self.session = session

    def list_all(self):
        return booking_type_service.list_types(self.session)

    def get(self, type_id):
        return booking_type_service.get_type(self.session, type_id)

    def create(self, data):
        return booking_type_service.create_type(self.session, data)

    def update(self, type_id, data):
        return booking_type_service.update_type(self.session, type_id, data)

    def delete(self, type_id):
        return booking_type_service.delete_type(self.session, type_id)
