from service import auth_service


class AuthController:
    def __init__(self, session):
        self.session = session

    def authenticate(self, email: str, password: str):
        return auth_service.authenticate(self.session, email, password)

    def create_user(self, email: str, password: str):
        return auth_service.create_user(self.session, email, password)

    def is_locked_out(self, email: str) -> bool:
        return auth_service.is_locked_out(email)

    def record_failure(self, email: str) -> None:
        return auth_service.record_failure(email)

    def clear_attempts(self, email: str) -> None:
        return auth_service.clear_attempts(email)
