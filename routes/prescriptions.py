"""Prescriptions page - MySQL (Egemen Kuş).

Tables used:
  Prescription          (e_code PK, issue_date, color, doctor_diploma_no FK,
                         patient_tc_no FK, pharmacy_license_no FK, NULL = not dispensed yet)
  Prescription_Medicine (e_code + barcode PK, dosage, box_count)  -> medicines on a prescription

Pages:
  /prescriptions/                         Read: list + filter (color, date range, status, text)
  /prescriptions/new                      Create
  /prescriptions/<e_code>                 Detail: prescription + its medicines (add / remove)
  /prescriptions/<e_code>/edit            Update
  /prescriptions/<e_code>/delete          Delete (its medicine rows are removed by ON DELETE CASCADE)
  /prescriptions/<e_code>/medicines       Add a medicine to the prescription
  /prescriptions/<e_code>/medicines/<barcode>/delete   Remove a medicine from the prescription
"""
import re
from datetime import date

import mysql.connector
from flask import Blueprint, flash, redirect, render_template, request, url_for

from db import execute, mysql_error_message, query

bp = Blueprint("prescriptions", __name__, url_prefix="/prescriptions")

COLORS = ["White", "Red", "Green", "Orange", "Purple"]   # same as the ENUM in schema.sql
E_CODE_PATTERN = re.compile(r"^[A-Z0-9-]{3,20}$")
MAX_BOXES = 99


# ----------------------------------------------------------------- helpers
def _choices():
    """Doctors, patients and pharmacies for the dropdowns (all read from MySQL)."""
    doctors = query("""SELECT d.diploma_no, d.name, d.specialty, h.name AS hospital
                       FROM Doctor d JOIN Hospital h ON h.hospital_id = d.hospital_id
                       ORDER BY d.name""")
    patients = query("SELECT tc_no, name, birth_date FROM Patient ORDER BY name")
    pharmacies = query("SELECT license_no, name, city FROM Pharmacy ORDER BY name")
    return {"doctors": doctors, "patients": patients, "pharmacies": pharmacies}


def _parse_date(value):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def _validate(form, choices, creating):
    """Return (data, errors). data is only safe to save when errors is empty."""
    errors = []
    data = {
        "e_code": form.get("e_code", "").strip().upper(),
        "issue_date": form.get("issue_date", "").strip(),
        "color": form.get("color", ""),
        "doctor_diploma_no": form.get("doctor_diploma_no", ""),
        "patient_tc_no": form.get("patient_tc_no", ""),
        "pharmacy_license_no": form.get("pharmacy_license_no", "") or None,
    }

    if creating and not E_CODE_PATTERN.match(data["e_code"]):
        errors.append("E-code is required: 3–20 characters, only letters, digits and '-' (e.g. ERX-0007).")

    issued = _parse_date(data["issue_date"])
    if issued is None:
        errors.append("Please enter a valid issue date.")
    elif issued > date.today():
        errors.append("Issue date cannot be in the future.")

    if data["color"] not in COLORS:
        errors.append("Please select a prescription color.")

    if data["doctor_diploma_no"] not in {d["diploma_no"] for d in choices["doctors"]}:
        errors.append("Please select an existing doctor.")

    patient = next((p for p in choices["patients"] if p["tc_no"] == data["patient_tc_no"]), None)
    if patient is None:
        errors.append("Please select an existing patient.")
    elif issued and issued < patient["birth_date"]:
        errors.append("Issue date cannot be before the patient's birth date.")

    if data["pharmacy_license_no"] and \
            data["pharmacy_license_no"] not in {p["license_no"] for p in choices["pharmacies"]}:
        errors.append("Please select an existing pharmacy (or 'Not dispensed yet').")

    return data, errors


def _next_e_code():
    """Suggest the next free code in the ERX-0001 series for the 'new' form."""
    row = query("""SELECT MAX(CAST(SUBSTRING(e_code, 5) AS UNSIGNED)) AS n
                   FROM Prescription WHERE e_code REGEXP '^ERX-[0-9]+$'""", one=True)
    return f"ERX-{(row['n'] or 0) + 1:04d}"


def _get_prescription(e_code):
    return query("""SELECT pr.*, d.name AS doctor, d.specialty, h.name AS hospital,
                           pa.name AS patient, pa.birth_date, pa.insurance_type,
                           ph.name AS pharmacy, ph.city AS pharmacy_city
                    FROM Prescription pr
                    JOIN Doctor d   ON d.diploma_no = pr.doctor_diploma_no
                    JOIN Hospital h ON h.hospital_id = d.hospital_id
                    JOIN Patient pa ON pa.tc_no = pr.patient_tc_no
                    LEFT JOIN Pharmacy ph ON ph.license_no = pr.pharmacy_license_no
                    WHERE pr.e_code = %s""", (e_code,), one=True)


def _render_form(mode, prescription, status=200):
    return render_template("prescriptions/form.html", mode=mode, p=prescription,
                           colors=COLORS, today=date.today().isoformat(), **_choices()), status


# -------------------------------------------------------------------- READ
@bp.route("/")
def index():
    f = {
        "color": request.args.get("color", ""),
        "date_from": request.args.get("date_from", ""),
        "date_to": request.args.get("date_to", ""),
        "status": request.args.get("status", ""),
        "q": request.args.get("q", "").strip(),
    }
    where, params = [], []

    if f["color"] in COLORS:
        where.append("pr.color = %s")
        params.append(f["color"])

    d_from, d_to = _parse_date(f["date_from"]), _parse_date(f["date_to"])
    if (f["date_from"] and d_from is None) or (f["date_to"] and d_to is None):
        flash("Invalid date in the filter; it was ignored.", "warning")
    if d_from and d_to and d_from > d_to:
        flash("'From' date is after the 'To' date, so no prescription can match.", "warning")
    if d_from:
        where.append("pr.issue_date >= %s")
        params.append(d_from)
    if d_to:
        where.append("pr.issue_date <= %s")
        params.append(d_to)

    if f["status"] == "dispensed":
        where.append("pr.pharmacy_license_no IS NOT NULL")
    elif f["status"] == "pending":
        where.append("pr.pharmacy_license_no IS NULL")

    if f["q"]:
        where.append("(pr.e_code LIKE %s OR pa.name LIKE %s OR d.name LIKE %s)")
        params += [f"%{f['q']}%"] * 3

    rows = query(f"""SELECT pr.e_code, pr.issue_date, pr.color,
                            d.name AS doctor, d.specialty, pa.name AS patient,
                            ph.name AS pharmacy, ph.city AS pharmacy_city,
                            (SELECT COUNT(*) FROM Prescription_Medicine pm
                              WHERE pm.e_code = pr.e_code) AS medicine_count
                     FROM Prescription pr
                     JOIN Doctor d   ON d.diploma_no = pr.doctor_diploma_no
                     JOIN Patient pa ON pa.tc_no = pr.patient_tc_no
                     LEFT JOIN Pharmacy ph ON ph.license_no = pr.pharmacy_license_no
                     {'WHERE ' + ' AND '.join(where) if where else ''}
                     ORDER BY pr.issue_date DESC, pr.e_code DESC""", tuple(params))
    return render_template("prescriptions/index.html", rows=rows, colors=COLORS, filters=f)


# ------------------------------------------------------------------ CREATE
@bp.route("/new", methods=["GET", "POST"])
def create():
    if request.method == "GET":
        return _render_form("create", {"e_code": _next_e_code(),
                                       "issue_date": date.today().isoformat()})

    data, errors = _validate(request.form, _choices(), creating=True)
    if not errors:
        try:
            execute("""INSERT INTO Prescription (e_code, issue_date, color, doctor_diploma_no,
                                                 patient_tc_no, pharmacy_license_no)
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (data["e_code"], data["issue_date"], data["color"], data["doctor_diploma_no"],
                     data["patient_tc_no"], data["pharmacy_license_no"]))
            flash(f"Prescription {data['e_code']} created. Now add its medicines below.", "success")
            return redirect(url_for("prescriptions.detail", e_code=data["e_code"]))
        except mysql.connector.Error as err:
            if err.errno == 1062:
                errors.append(f"A prescription with e-code {data['e_code']} already exists.")
            else:
                errors.append(mysql_error_message(err))
    for e in errors:
        flash(e, "danger")
    return _render_form("create", data, 400)


# ------------------------------------------------------------ READ (detail)
@bp.route("/<e_code>")
def detail(e_code, new_line=None, status=200):
    p = _get_prescription(e_code)
    if p is None:
        flash(f"Prescription {e_code} not found.", "danger")
        return redirect(url_for("prescriptions.index"))
    lines = query("""SELECT pm.barcode, pm.dosage, pm.box_count,
                            m.name, m.active_ingredient, m.form, m.price,
                            pm.box_count * m.price AS subtotal
                     FROM Prescription_Medicine pm JOIN Medicine m ON m.barcode = pm.barcode
                     WHERE pm.e_code = %s ORDER BY m.name""", (e_code,))
    medicines = query("SELECT barcode, name, active_ingredient, form FROM Medicine ORDER BY name")
    return render_template("prescriptions/detail.html", p=p, lines=lines, medicines=medicines,
                           on_prescription={l["barcode"] for l in lines},
                           total=sum(l["subtotal"] for l in lines),
                           new_line=new_line or {}, max_boxes=MAX_BOXES), status


# ------------------------------------------------------------------ UPDATE
@bp.route("/<e_code>/edit", methods=["GET", "POST"])
def edit(e_code):
    current = _get_prescription(e_code)
    if current is None:
        flash(f"Prescription {e_code} not found.", "danger")
        return redirect(url_for("prescriptions.index"))
    if request.method == "GET":
        current["issue_date"] = current["issue_date"].isoformat()
        return _render_form("edit", current)

    data, errors = _validate(request.form, _choices(), creating=False)
    data["e_code"] = e_code   # the key itself is not editable
    if not errors:
        try:
            execute("""UPDATE Prescription
                       SET issue_date = %s, color = %s, doctor_diploma_no = %s,
                           patient_tc_no = %s, pharmacy_license_no = %s
                       WHERE e_code = %s""",
                    (data["issue_date"], data["color"], data["doctor_diploma_no"],
                     data["patient_tc_no"], data["pharmacy_license_no"], e_code))
            flash(f"Prescription {e_code} updated.", "success")
            return redirect(url_for("prescriptions.detail", e_code=e_code))
        except mysql.connector.Error as err:
            errors.append(mysql_error_message(err))
    for e in errors:
        flash(e, "danger")
    return _render_form("edit", data, 400)


# ------------------------------------------------------------------ DELETE
@bp.route("/<e_code>/delete", methods=["POST"])
def delete(e_code):
    try:
        count = query("SELECT COUNT(*) AS n FROM Prescription_Medicine WHERE e_code = %s",
                      (e_code,), one=True)["n"]
        if execute("DELETE FROM Prescription WHERE e_code = %s", (e_code,)) == 1:
            flash(f"Prescription {e_code} deleted (with {count} medicine line(s)).", "success")
        else:
            flash(f"Prescription {e_code} not found.", "danger")
    except mysql.connector.Error as err:
        flash(mysql_error_message(err), "danger")
    return redirect(url_for("prescriptions.index"))


# ------------------------------------------- Prescription_Medicine: ADD / REMOVE
@bp.route("/<e_code>/medicines", methods=["POST"])
def add_medicine(e_code):
    if _get_prescription(e_code) is None:
        flash(f"Prescription {e_code} not found.", "danger")
        return redirect(url_for("prescriptions.index"))

    line = {
        "barcode": request.form.get("barcode", ""),
        "dosage": request.form.get("dosage", "").strip(),
        "box_count": request.form.get("box_count", "").strip(),
    }
    errors = []
    medicine = query("SELECT name FROM Medicine WHERE barcode = %s", (line["barcode"],), one=True)
    if medicine is None:
        errors.append("Please select an existing medicine.")
    if not 1 <= len(line["dosage"]) <= 50:
        errors.append("Dosage is required (max 50 characters), e.g. '2x1 after meals'.")
    try:
        boxes = int(line["box_count"])
        if not 1 <= boxes <= MAX_BOXES:
            raise ValueError
    except ValueError:
        errors.append(f"Box count must be a whole number from 1 to {MAX_BOXES}.")

    if not errors:
        try:
            execute("""INSERT INTO Prescription_Medicine (e_code, barcode, dosage, box_count)
                       VALUES (%s, %s, %s, %s)""", (e_code, line["barcode"], line["dosage"], boxes))
            flash(f"{medicine['name']} added to {e_code}.", "success")
            return redirect(url_for("prescriptions.detail", e_code=e_code))
        except mysql.connector.Error as err:
            if err.errno == 1062:
                errors.append(f"{medicine['name']} is already on this prescription. "
                              "Remove it first if you want to change its dosage or box count.")
            else:
                errors.append(mysql_error_message(err))
    for e in errors:
        flash(e, "danger")
    return detail(e_code, new_line=line, status=400)


@bp.route("/<e_code>/medicines/<barcode>/delete", methods=["POST"])
def remove_medicine(e_code, barcode):
    try:
        if execute("DELETE FROM Prescription_Medicine WHERE e_code = %s AND barcode = %s",
                   (e_code, barcode)) == 1:
            flash(f"Medicine removed from {e_code}.", "success")
        else:
            flash("That medicine is not on this prescription.", "danger")
    except mysql.connector.Error as err:
        flash(mysql_error_message(err), "danger")
    return redirect(url_for("prescriptions.detail", e_code=e_code))
