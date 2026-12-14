from service import series_service


class SeriesController:
    def __init__(self, session):
        self.session = session

    def list_all(self):
        return series_service.list_series(self.session)

    def get(self, series_id):
        return series_service.get_series(self.session, series_id)

    def list_occurrences(self, series_id):
        return series_service.list_occurrences(self.session, series_id)

    def preview(self, data):
        return series_service.preview_series(self.session, data)

    def create(self, data):
        return series_service.create_series(self.session, data)

    def delete(self, series_id):
        return series_service.delete_series(self.session, series_id)
