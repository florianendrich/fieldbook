"""Seed demo data (FV Thüngersheim) for development/demo. Idempotent."""

from datetime import datetime, time
from zoneinfo import ZoneInfo

from sqlalchemy import select

from database import database_controller
from database.models.booker import Booker
from database.models.booking import Booking
from database.models.booking_type import BookingType
from database.models.contact import Contact
from database.models.resource import Resource
from service import settings_service

session = database_controller.session


def seed():
    if session.scalars(select(Resource)).first() is not None:
        print("Demo-Daten existieren bereits — überspringe.")
        return

    settings = settings_service.get_settings(session)
    settings.club_name = "FV Thüngersheim"

    resources = [
        Resource(name="Kunstrasenplatz", kind="field", size="105 x 68 m", sort_order=0),
        Resource(name="Rasenplatz", kind="field", size="105 x 68 m", sort_order=1),
    ]
    session.add_all(resources)
    session.flush()

    types = [
        BookingType(name="Training", color="#2563eb"),
        BookingType(name="Externes Training", color="#0ea5e9"),
        BookingType(name="Spiel", color="#16a34a"),
        BookingType(name="Externes Spiel", color="#f59e0b"),
        BookingType(name="Sperrung", color="#dc2626", is_block=True),
    ]
    session.add_all(types)
    session.flush()

    contacts = [
        Contact(name="Max Mustermann", phone="0151/12345678"),
        Contact(name="Erika Beispiel", phone="0170/98765432"),
    ]
    session.add_all(contacts)
    session.flush()

    bookers = [
        Booker(name="1. Mannschaft", kind="team", size=25),
        Booker(name="2. Mannschaft", kind="team", size=22),
        Booker(name="AH", kind="team", size=18),
        Booker(name="Jugend", kind="team", size=30),
        Booker(name="SV Beispielhausen", kind="club", size=20),
    ]
    for booker in bookers:
        booker.contacts = contacts
    session.add_all(bookers)
    session.flush()

    today = datetime.now(ZoneInfo("Europe/Berlin")).date()
    training = types[0]
    game = types[2]
    block = types[4]
    first_team = bookers[0]

    session.add_all(
        [
            Booking(
                resource_id=resources[0].id,
                areas_mask=15,
                date=today,
                start_time=time(18, 0),
                end_time=time(20, 0),
                type_id=training.id,
                title="Training 1. Mannschaft",
                booker_id=first_team.id,
                show_public=True,
            ),
            Booking(
                resource_id=resources[0].id,
                areas_mask=3,
                date=today,
                start_time=time(17, 0),
                end_time=time(18, 0),
                type_id=game.id,
                title="Spiel Jugend",
                booker_id=bookers[3].id,
                show_public=True,
            ),
            Booking(
                resource_id=resources[1].id,
                areas_mask=15,
                date=today,
                start_time=time(8, 0),
                end_time=time(12, 0),
                type_id=block.id,
                title="Platzpflege",
                show_public=True,
            ),
        ]
    )
    session.commit()
    print("Demo-Daten angelegt (FV Thüngersheim): 2 Plätze, 5 Arten, 5 Bucher, 3 Buchungen.")


if __name__ == "__main__":
    seed()
