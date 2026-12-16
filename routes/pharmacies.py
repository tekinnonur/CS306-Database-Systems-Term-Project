"""Pharmacies page - MySQL (Altyn Jytdanova).

Tables: Pharmacy (full CRUD), Pharmacist (add / delete), Duty_Day (add / delete).
Pharmacy can be searched by city and district.
"""
import re
from datetime import date

import mysql.connector
from flask import Blueprint, flash, redirect, render_template, request, url_for

from db import execute, mysql_error_message, query

bp = Blueprint("pharmacies", __name__, url_prefix="/pharmacies")

CODE = re.compile(r"[A-Za-z0-9-]{3,20}")        # license no / diploma no
PHONE = re.compile(r"[0-9 +()-]{7,20}")


def _run(sql, params, success):
    """Run one INSERT / UPDATE / DELETE and show the result to the user."""
    try:
        execute(sql, params)
    except mysql.connector.Error as err:
        flash(mysql_error_message(err), "danger")
        return False
    flash(success, "success")
    return True


def _flash_all(errors):
    for message in errors:
        flash(message, "danger")


def _get_pharmacy(license_no):
    return query("SELECT * FROM Pharmacy WHERE license_no = %s", (license_no,), one=True)


def _free_pharmacists(current_owner=None):
    """Pharmacists who can be chosen as owner (one pharmacist owns at most one pharmacy)."""
    return query("""SELECT ph.diploma_no, ph.name FROM Pharmacist ph
        LEFT JOIN Pharmacy p ON p.owner_diploma_no = ph.diploma_no
        WHERE p.license_no IS NULL OR ph.diploma_no = %s
        ORDER BY ph.name""", (current_owner,))


# ------------------------------------------------------------------ READ
@bp.route("/")
def index():
    city = request.args.get("city", "").strip()
    district = request.args.get("district", "").strip()

    where, params = [], []
    if city:
        where.append("p.city = %s")
        params.append(city)
    if district:
        where.append("p.district LIKE %s")
        params.append(f"%{district}%")
    where_sql = "WHERE " + " AND ".join(where) if where else ""

    pharmacies = query(f"""SELECT p.*, ph.name AS owner,
            (SELECT COUNT(*) FROM Stock s WHERE s.license_no = p.license_no) AS stock_count,
            (SELECT COUNT(*) FROM Duty_Day d WHERE d.license_no = p.license_no) AS duty_count
        FROM Pharmacy p JOIN Pharmacist ph ON ph.diploma_no = p.owner_diploma_no
        {where_sql}
        ORDER BY p.city, p.name""", tuple(params))

    return render_template(
        "pharmacies/index.html",
        pharmacies=pharmacies,
        cities=[r["city"] for r in query("SELECT DISTINCT city FROM Pharmacy ORDER BY city")],
        all_pharmacies=query("SELECT license_no, name FROM Pharmacy ORDER BY name"),
        pharmacists=query("""SELECT ph.*, p.name AS pharmacy FROM Pharmacist ph
            LEFT JOIN Pharmacy p ON p.owner_diploma_no = ph.diploma_no
            ORDER BY ph.name"""),
        duty_days=query("""SELECT d.license_no, d.duty_date, p.name, p.district
            FROM Duty_Day d JOIN Pharmacy p ON p.license_no = d.license_no
            ORDER BY d.duty_date, p.name"""),
        filters={"city": city, "district": district},
    )


# ------------------------------------------------------- CREATE / UPDATE
def _validate(form, license_no, current_owner=None):
    """Return (data, errors) for the pharmacy form."""
    data = {k: form.get(k, "").strip() for k in ("name", "city", "district", "phone", "owner_diploma_no")}
    data["license_no"] = license_no
    errors = []
    if not CODE.fullmatch(license_no):
        errors.append("License no must be 3-20 characters: letters, digits or '-'.")
    if not 2 <= len(data["name"]) <= 100:
        errors.append("Name must be between 2 and 100 characters.")
    for key in ("city", "district"):
        if not 2 <= len(data[key]) <= 50:
            errors.append(f"{key.title()} must be between 2 and 50 characters.")
    if data["phone"] and not PHONE.fullmatch(data["phone"]):
        errors.append("Phone must be 7-20 characters: digits, spaces, + ( ) -.")
    if data["owner_diploma_no"] not in [p["diploma_no"] for p in _free_pharmacists(current_owner)]:
        errors.append("Please select a pharmacist who does not own another pharmacy.")
    return data, errors


def _form(pharmacy, mode, current_owner=None, status=200):
    return render_template("pharmacies/form.html", pharmacy=pharmacy, mode=mode,
                           owners=_free_pharmacists(current_owner)), status


@bp.route("/new", methods=["GET", "POST"])
def create():
    if request.method == "GET":
        return _form({}, "create")
    data, errors = _validate(request.form, request.form.get("license_no", "").strip())
    if not errors and _get_pharmacy(data["license_no"]):
        errors.append("A pharmacy with this license no already exists.")
    if errors:
        _flash_all(errors)
        return _form(data, "create", status=400)
    ok = _run("""INSERT INTO Pharmacy (license_no, name, city, district, phone, owner_diploma_no)
        VALUES (%s, %s, %s, %s, %s, %s)""",
        (data["license_no"], data["name"], data["city"], data["district"],
         data["phone"] or None, data["owner_diploma_no"]), "Pharmacy added.")
    return redirect(url_for("pharmacies.index")) if ok else _form(data, "create", status=400)


@bp.route("/<license_no>/edit", methods=["GET", "POST"])
def edit(license_no):
    pharmacy = _get_pharmacy(license_no)
    if pharmacy is None:
        flash("Pharmacy not found.", "danger")
        return redirect(url_for("pharmacies.index"))
    owner = pharmacy["owner_diploma_no"]
    if request.method == "GET":
        return _form(pharmacy, "edit", owner)

    # license_no comes from the URL, never from the form: MongoDB reviews refer to it
    data, errors = _validate(request.form, pharmacy["license_no"], owner)
    if errors:
        _flash_all(errors)
        return _form(data, "edit", owner, status=400)
    ok = _run("""UPDATE Pharmacy SET name = %s, city = %s, district = %s, phone = %s,
        owner_diploma_no = %s WHERE license_no = %s""",
        (data["name"], data["city"], data["district"], data["phone"] or None,
         data["owner_diploma_no"], license_no), "Pharmacy updated.")
    return redirect(url_for("pharmacies.index")) if ok else _form(data, "edit", owner, status=400)


# ---------------------------------------------------------------- DELETE
@bp.route("/<license_no>/delete", methods=["POST"])
def delete(license_no):
    if _get_pharmacy(license_no) is None:
        flash("Pharmacy not found.", "danger")
    else:
        _run("DELETE FROM Pharmacy WHERE license_no = %s", (license_no,), "Pharmacy deleted.")
    return redirect(url_for("pharmacies.index"))


# ------------------------------------------------------------ PHARMACIST
@bp.route("/pharmacists/add", methods=["POST"])
def add_pharmacist():
    diploma_no = request.form.get("diploma_no", "").strip()
    name = request.form.get("name", "").strip()
    year = request.form.get("graduation_year", "").strip()
    errors = []
    if not CODE.fullmatch(diploma_no):
        errors.append("Diploma no must be 3-20 characters: letters, digits or '-'.")
    if not 2 <= len(name) <= 100:
        errors.append("Pharmacist name must be between 2 and 100 characters.")
    if year not in [str(y) for y in range(1950, date.today().year + 1)]:
        errors.append(f"Graduation year must be between 1950 and {date.today().year}.")
    if errors:
        _flash_all(errors)
    else:
        _run("INSERT INTO Pharmacist (diploma_no, name, graduation_year) VALUES (%s, %s, %s)",
             (diploma_no, name, int(year)), "Pharmacist added.")
    return redirect(url_for("pharmacies.index", _anchor="pharmacists"))


@bp.route("/pharmacists/<diploma_no>/delete", methods=["POST"])
def delete_pharmacist(diploma_no):
    owned = query("SELECT name FROM Pharmacy WHERE owner_diploma_no = %s", (diploma_no,), one=True)
    if owned:
        flash(f"This pharmacist cannot be deleted because they own {owned['name']}.", "danger")
    else:
        _run("DELETE FROM Pharmacist WHERE diploma_no = %s", (diploma_no,), "Pharmacist deleted.")
    return redirect(url_for("pharmacies.index", _anchor="pharmacists"))


# -------------------------------------------------------------- DUTY DAY
@bp.route("/duty-days/add", methods=["POST"])
def add_duty_day():
    license_no = request.form.get("license_no", "").strip()
    try:
        duty_date = date.fromisoformat(request.form.get("duty_date", ""))
        if not 2000 <= duty_date.year <= 2100:
            raise ValueError
    except ValueError:
        duty_date = None

    if _get_pharmacy(license_no) is None:
        flash("Please select an existing pharmacy.", "danger")
    elif duty_date is None:
        flash("Please enter a valid duty date.", "danger")
    else:
        _run("INSERT INTO Duty_Day (license_no, duty_date) VALUES (%s, %s)",
             (license_no, duty_date), "Duty day added.")
    return redirect(url_for("pharmacies.index", _anchor="duty-days"))


@bp.route("/duty-days/remove", methods=["POST"])
def delete_duty_day():
    _run("DELETE FROM Duty_Day WHERE license_no = %s AND duty_date = %s",
         (request.form.get("license_no", ""), request.form.get("duty_date", "")), "Duty day deleted.")
    return redirect(url_for("pharmacies.index", _anchor="duty-days"))
