from database.models.setting import Setting


def get_settings(session):
    settings = session.get(Setting, 1)
    if settings is None:
        settings = Setting(id=1)
        session.add(settings)
        session.commit()
    return settings


def update_settings(session, data):
    settings = get_settings(session)
    settings.grid_minutes = int(data.get("grid_minutes") or 15)
    settings.region = (data.get("region") or "DE-BY").strip() or "DE-BY"
    settings.club_name = (data.get("club_name") or "").strip()
    settings.color_primary = (data.get("color_primary") or "#15803d").strip()
    settings.color_secondary = (data.get("color_secondary") or "#22c55e").strip()
    settings.public_show_booker = bool(data.get("public_show_booker"))
    settings.public_show_contact_name = bool(data.get("public_show_contact_name"))
    settings.public_show_contact_phone = bool(data.get("public_show_contact_phone"))
    settings.public_show_contact_email = bool(data.get("public_show_contact_email"))
    settings.public_show_size = bool(data.get("public_show_size"))
    session.commit()
    return settings
