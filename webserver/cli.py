from datetime import date

import click

from controller import auth_controller, settings_controller
from database import database_controller
from service import holiday_service
from service.errors import ServiceError, ValidationError
from webserver import app


@app.cli.command("create-admin")
@click.argument("email")
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
def create_admin(email, password):
    """Create an admin user, or reset its password if it already exists."""
    try:
        auth_controller.create_user(email, password)
    except ValidationError as e:
        raise click.ClickException(str(e)) from e
    click.echo(f"Admin user '{email}' is ready.")


@app.cli.command("refresh-holidays")
@click.option("--year", type=int, default=None)
@click.option("--region", default=None)
def refresh_holidays(year, region):
    """Fetch public + school holidays for the configured region and cache them."""
    settings = settings_controller.get()
    region = region or settings.region
    year = year or date.today().year
    try:
        count = holiday_service.fetch_and_cache(database_controller.session, region, year)
        click.echo(f"{count} Feiertage/Schulferien gecacht ({region} {year}).")
    except ServiceError as e:
        raise click.ClickException(str(e)) from e
