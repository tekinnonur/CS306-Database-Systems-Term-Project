"""Prescriptions page - MySQL (Egemen Kuş).

STARTER FILE: Read (list) already works so you can see the pattern.
Still to do by Egemen Kuş:
- Create / Update / Delete prescription (doctor, patient, pharmacy from dropdowns)
- Add / remove medicines on a prescription (Prescription_Medicine)
- Filter by color and date
Pattern to copy: routes/reviews.py (validation, flash messages, form.html, delete).
For MySQL use db.query() / db.execute(); wrap execute() in
try/except mysql.connector.Error and flash(mysql_error_message(err), "danger").
"""
from flask import Blueprint, render_template

from db import query

bp = Blueprint("prescriptions", __name__, url_prefix="/prescriptions")


@bp.route("/")
def index():
    rows = query("""SELECT pr.e_code, pr.issue_date, pr.color, d.name AS doctor, pa.name AS patient,
               COALESCE(ph.name, 'Not dispensed') AS pharmacy
        FROM Prescription pr
        JOIN Doctor d   ON d.diploma_no = pr.doctor_diploma_no
        JOIN Patient pa ON pa.tc_no = pr.patient_tc_no
        LEFT JOIN Pharmacy ph ON ph.license_no = pr.pharmacy_license_no
        ORDER BY pr.issue_date DESC""")
    return render_template("prescriptions/index.html", rows=rows)
