"""Medicines & Stock page - MySQL (Ece Gönüldaş).

STARTER FILE: Read (list) already works so you can see the pattern.
Still to do by Ece Gönüldaş:
- Create / Update / Delete medicine (manufacturer chosen from Manufacturer)
- Search by name / active ingredient, filter by form
- Stock entries per pharmacy (expiration date, box count)
Pattern to copy: routes/reviews.py (validation, flash messages, form.html, delete).
For MySQL use db.query() / db.execute(); wrap execute() in
try/except mysql.connector.Error and flash(mysql_error_message(err), "danger").
"""
from flask import Blueprint, render_template

from db import query

bp = Blueprint("medicines", __name__, url_prefix="/medicines")


@bp.route("/")
def index():
    rows = query("""SELECT m.barcode, m.name, m.active_ingredient, m.form, m.price,
               m.manufacturer_name AS manufacturer
        FROM Medicine m ORDER BY m.name""")
    return render_template("medicines/index.html", rows=rows)
