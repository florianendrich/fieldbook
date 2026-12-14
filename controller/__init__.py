from database import database_controller

from .auth_controller import AuthController

auth_controller = AuthController(database_controller.session)
