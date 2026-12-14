"""Pharmacies page - MySQL (Altyn Jytdanova).

STARTER FILE: Read (list) already works so you can see the pattern.
Still to do by Altyn Jytdanova:
- Create / Update / Delete pharmacy (owner chosen from Pharmacist)
- Search / filter by city and district
- Add / remove duty days (Duty_Day), manage pharmacists
Pattern to copy: routes/reviews.py (validation, flash messages, form.html, delete).
For MySQL use db.query() / db.execute(); wrap execute() in
try/except mysql.connector.Error and flash(mysql_error_message(err), "danger").
"""
from flask import Blueprint, render_template

from db import query

bp = Blueprint("pharmacies", __name__, url_prefix="/pharmacies")


@bp.route("/")
def index():
    rows = query("""SELECT p.license_no, p.name, p.city, p.district, p.phone, ph.name AS owner
        FROM Pharmacy p JOIN Pharmacist ph ON ph.diploma_no = p.owner_diploma_no
        ORDER BY p.city, p.name""")
    return render_template("pharmacies/index.html", rows=rows)
