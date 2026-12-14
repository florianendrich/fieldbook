from service import areas
from webserver import app


@app.template_filter("area_label")
def area_label(mask):
    return areas.label(mask)
