import click

from controller import auth_controller
from service.errors import ValidationError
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
