from service import settings_service


class SettingsController:
    def __init__(self, session):
        self.session = session

    def get(self):
        return settings_service.get_settings(self.session)

    def update(self, data):
        return settings_service.update_settings(self.session, data)
