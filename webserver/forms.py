from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateField,
    IntegerField,
    SelectField,
    SelectMultipleField,
    StringField,
    TextAreaField,
    TimeField,
)
from wtforms.validators import DataRequired, Optional

RESOURCE_KIND_CHOICES = [("field", "Feld"), ("hall", "Halle")]
BOOKER_KIND_CHOICES = [("team", "Mannschaft"), ("club", "Verein"), ("other", "Sonstiges")]
DIVISION_CHOICES = [
    ("quarters", "Viertel (4 Bereiche)"),
    ("halves", "Hälften (2 Bereiche)"),
    ("none", "Nicht teilbar (Ganzes Feld)"),
]


class ResourceForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    kind = SelectField("Art", choices=RESOURCE_KIND_CHOICES, default="field")
    size = StringField("Größe", validators=[Optional()])
    divisions = SelectField("Teilbarkeit", choices=DIVISION_CHOICES, default="quarters")
    active = BooleanField("Aktiv", default=True)
    sort_order = IntegerField("Sortierung", validators=[Optional()], default=0)


class BookingTypeForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    color = StringField("Farbe", validators=[Optional()])
    is_block = BooleanField("Sperrtyp (z. B. Wartung, Wetter, Winterpause)")


class BookerForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    kind = SelectField("Art", choices=BOOKER_KIND_CHOICES, default="team")
    size = IntegerField("Personen", validators=[Optional()])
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
    public_show_size = BooleanField("Personen öffentlich anzeigen")


def optional_int(value):
    if value in (None, "", "None"):
        return None
    return int(value)


# All area masks that can appear in the area checkbox UI (for form validation).
# The service layer further validates the mask against the resource's divisions.
AREA_CHOICES = [
    (1, "Q1"),
    (2, "Q2"),
    (4, "Q3"),
    (8, "Q4"),
    (3, "Hälfte 1"),
    (12, "Hälfte 2"),
    (15, "Ganzes Feld"),
]


class BookingForm(FlaskForm):
    resource_id = SelectField("Ressource", coerce=int, validators=[DataRequired()])
    type_id = SelectField("Buchungsart", coerce=int, validators=[DataRequired()])
    areas = SelectMultipleField(
        "Bereiche",
        coerce=int,
        choices=AREA_CHOICES,
        validators=[DataRequired()],
    )
    date = DateField("Datum", format="%Y-%m-%d", validators=[DataRequired()])
    start_time = TimeField("Start", format="%H:%M", validators=[DataRequired()])
    end_time = TimeField("Ende", format="%H:%M", validators=[DataRequired()])
    title = StringField("Titel", validators=[Optional()])
    booker_id = SelectField("Bucher", coerce=optional_int, validators=[Optional()])
    contact_id = SelectField("Kontakt", coerce=optional_int, validators=[Optional()])
    size = IntegerField("Personen", validators=[Optional()])
    internal_note = TextAreaField("Interne Notiz", validators=[Optional()])
    public_note = TextAreaField("Öffentliche Notiz", validators=[Optional()])
    show_public = BooleanField("Öffentlich sichtbar", default=True)


WEEKDAY_CHOICES = [
    (0, "Montag"),
    (1, "Dienstag"),
    (2, "Mittwoch"),
    (3, "Donnerstag"),
    (4, "Freitag"),
    (5, "Samstag"),
    (6, "Sonntag"),
]


class BookingSeriesForm(FlaskForm):
    resource_id = SelectField("Ressource", coerce=int, validators=[DataRequired()])
    type_id = SelectField("Buchungsart", coerce=int, validators=[DataRequired()])
    areas = SelectMultipleField(
        "Bereiche",
        coerce=int,
        choices=AREA_CHOICES,
        validators=[DataRequired()],
    )
    weekday = SelectField(
        "Wochentag", coerce=int, choices=WEEKDAY_CHOICES, validators=[DataRequired()]
    )
    start_date = DateField("Von", format="%Y-%m-%d", validators=[DataRequired()])
    end_date = DateField("Bis", format="%Y-%m-%d", validators=[DataRequired()])
    start_time = TimeField("Start", format="%H:%M", validators=[DataRequired()])
    end_time = TimeField("Ende", format="%H:%M", validators=[DataRequired()])
    interval = SelectField(
        "Intervall",
        coerce=int,
        choices=[
            (1, "wöchentlich"),
            (2, "alle 2 Wochen"),
            (3, "alle 3 Wochen"),
            (4, "alle 4 Wochen"),
        ],
        default=1,
    )
    title = StringField("Titel", validators=[Optional()])
    booker_id = SelectField("Bucher", coerce=optional_int, validators=[Optional()])
    contact_id = SelectField("Kontakt", coerce=optional_int, validators=[Optional()])
    size = IntegerField("Personen", validators=[Optional()])
    internal_note = TextAreaField("Interne Notiz", validators=[Optional()])
    public_note = TextAreaField("Öffentliche Notiz", validators=[Optional()])
    show_public = BooleanField("Öffentlich sichtbar", default=True)
    skip_holidays = BooleanField("Feiertage überspringen", default=True)
    confirm = BooleanField("Vorschau geprüft — Buchungen anlegen")
