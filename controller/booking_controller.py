from service import booking_service


class BookingController:
    def __init__(self, session):
        self.session = session

    def list_for_date(self, day):
        return booking_service.list_bookings_for_date(self.session, day)

    def list_between(self, start, end):
        return booking_service.list_bookings_between(self.session, start, end)

    def get(self, booking_id):
        return booking_service.get_booking(self.session, booking_id)

    def create(self, data):
        return booking_service.create_booking(self.session, data)

    def update(self, booking_id, data):
        return booking_service.update_booking(self.session, booking_id, data)

    def delete(self, booking_id):
        return booking_service.delete_booking(self.session, booking_id)

    def cancel(self, booking_id):
        return booking_service.cancel_booking(self.session, booking_id)

    def reactivate(self, booking_id):
        return booking_service.reactivate_booking(self.session, booking_id)
