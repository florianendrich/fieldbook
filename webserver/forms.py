from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    IntegerField,
    SelectField,
    SelectMultipleField,
    StringField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Optional

RESOURCE_KIND_CHOICES = [("field", "Feld"), ("hall", "Halle")]
BOOKER_KIND_CHOICES = [("team", "Mannschaft"), ("club", "Verein"), ("other", "Sonstiges")]


class ResourceForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    kind = SelectField("Art", choices=RESOURCE_KIND_CHOICES, default="field")
    size = StringField("Größe", validators=[Optional()])
    active = BooleanField("Aktiv", default=True)
    sort_order = IntegerField("Sortierung", validators=[Optional()], default=0)


class BookingTypeForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    color = StringField("Farbe", validators=[Optional()])
    is_block = BooleanField("Sperrtyp (z. B. Wartung, Wetter, Winterpause)")


class BookerForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    kind = SelectField("Art", choices=BOOKER_KIND_CHOICES, default="team")
    size = IntegerField("Größe (Personen)", validators=[Optional()])
    notes = TextAreaField("Notizen", validators=[Optional()])
    active = BooleanField("Aktiv", default=True)
    contacts = SelectMultipleField("Kontakte", coerce=int, validators=[Optional()])


class ContactForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    phone = StringField("Telefon", validators=[Optional()])
    email = StringField("E-Mail", validators=[Optional()])
    notes = TextAreaField("Notizen", validators=[Optional()])


class SettingsForm(FlaskForm):
    club_name = StringField("Vereinsname", validators=[Optional()])
    color_primary = StringField("Primärfarbe", validators=[Optional()])
    color_secondary = StringField("Sekundärfarbe", validators=[Optional()])
    grid_minutes = IntegerField("Raster (Minuten)", validators=[DataRequired()])
    region = StringField("Region (z. B. DE-BY)", validators=[Optional()])
    public_show_booker = BooleanField("Bucher öffentlich anzeigen")
    public_show_contact_name = BooleanField("Kontaktname öffentlich anzeigen")
    public_show_contact_phone = BooleanField("Telefon öffentlich anzeigen")
    public_show_contact_email = BooleanField("E-Mail öffentlich anzeigen")
    public_show_size = BooleanField("Größe öffentlich anzeigen")
