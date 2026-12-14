from database import database_controller

from .auth_controller import AuthController
from .booker_controller import BookerController
from .booking_controller import BookingController
from .booking_type_controller import BookingTypeController
from .contact_controller import ContactController
from .resource_controller import ResourceController
from .series_controller import SeriesController
from .settings_controller import SettingsController

auth_controller = AuthController(database_controller.session)
booker_controller = BookerController(database_controller.session)
booking_controller = BookingController(database_controller.session)
booking_type_controller = BookingTypeController(database_controller.session)
contact_controller = ContactController(database_controller.session)
resource_controller = ResourceController(database_controller.session)
series_controller = SeriesController(database_controller.session)
settings_controller = SettingsController(database_controller.session)
